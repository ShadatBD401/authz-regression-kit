"""Read-only OpenAPI 3.x authorization case importer.

Only operations explicitly annotated with x-authz-regression are imported.
"""
from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import quote

import yaml

_ALLOWED_METHODS = {"get", "head", "options"}
_CASE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_ENV_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_PATH_PARAMETER = re.compile(r"\{([^{}]+)\}")


def generate_cases(spec_path: str | Path) -> list[dict]:
    """Convert explicitly annotated OpenAPI operations into runner case records."""
    try:
        spec = yaml.safe_load(Path(spec_path).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise ValueError(f"Unable to read valid OpenAPI YAML/JSON: {type(exc).__name__}") from exc

    if not isinstance(spec, dict):
        raise ValueError("OpenAPI document root must be a mapping.")
    version = spec.get("openapi")
    if not isinstance(version, str) or not re.match(r"^3\.(0|1)\.", version):
        raise ValueError("Only OpenAPI 3.0.x and 3.1.x documents are supported.")

    paths = spec.get("paths")
    if not isinstance(paths, dict) or not paths:
        raise ValueError("OpenAPI document must contain a non-empty paths mapping.")

    generated: list[dict] = []
    seen_ids: set[str] = set()
    for route, path_item in paths.items():
        if (
            not isinstance(route, str)
            or not route.startswith("/")
            or route.startswith("//")
            or "?" in route
            or "#" in route
            or "\\" in route
            or any(ord(char) < 32 or ord(char) == 127 for char in route)
        ):
            raise ValueError(f"Invalid OpenAPI path: {route!r}")
        if not isinstance(path_item, dict):
            continue

        for method, operation in path_item.items():
            if not isinstance(method, str):
                continue
            if method.lower() not in {
                "get", "head", "options", "post", "put", "patch", "delete", "trace"
            }:
                continue
            if not isinstance(operation, dict) or "x-authz-regression" not in operation:
                continue
            if method.lower() not in _ALLOWED_METHODS:
                raise ValueError(
                    f"{method.upper()} {route}: annotated mutating methods are not supported."
                )

            annotation = operation["x-authz-regression"]
            if not isinstance(annotation, dict) or not isinstance(annotation.get("checks"), list):
                raise ValueError(
                    f"{method.upper()} {route}: x-authz-regression must contain a checks list."
                )
            placeholders = set(_PATH_PARAMETER.findall(route))
            for check in annotation["checks"]:
                if not isinstance(check, dict):
                    raise ValueError(f"{method.upper()} {route}: each check must be a mapping.")
                required = {"id", "role", "expected_status"}
                if not required.issubset(check):
                    raise ValueError(
                        f"{method.upper()} {route}: each check requires id, role, expected_status."
                    )

                case_id = check["id"]
                if not isinstance(case_id, str) or not _CASE_ID.fullmatch(case_id):
                    raise ValueError("OpenAPI check id must be 1-128 safe characters.")
                if case_id in seen_ids:
                    raise ValueError(f"Duplicate generated case id: {case_id}")
                seen_ids.add(case_id)

                role = check["role"]
                if not isinstance(role, str) or not _ENV_NAME.fullmatch(role):
                    raise ValueError(f"{case_id}: role must be a valid environment-variable name.")
                status = check["expected_status"]
                if isinstance(status, bool) or not isinstance(status, int) or not 100 <= status <= 599:
                    raise ValueError(f"{case_id}: expected_status must be an HTTP status integer.")

                values = check.get("path_params", {})
                if not isinstance(values, dict):
                    raise ValueError(f"{case_id}: path_params must be a mapping.")
                if set(values) != placeholders:
                    if placeholders:
                        raise ValueError(
                            f"{case_id}: path_params must provide exactly: "
                            f"{', '.join(sorted(placeholders))}."
                        )
                    if values:
                        raise ValueError(f"{case_id}: path_params supplied for a path without parameters.")

                rendered_path = route
                for name in placeholders:
                    value = values[name]
                    if isinstance(value, bool) or not isinstance(value, (str, int)) or str(value) == "":
                        raise ValueError(f"{case_id}: path parameter {name} must be a non-empty string or integer.")
                    rendered_path = rendered_path.replace("{" + name + "}", quote(str(value), safe=""))

                generated.append({
                    "id": case_id,
                    "method": method.upper(),
                    "path": rendered_path,
                    "role": role,
                    "expected_status": status,
                    "description": check.get("description", operation.get("summary", "")),
                })

    if not generated:
        raise ValueError("No annotated, supported OpenAPI operations produced test cases.")
    return generated


def write_cases(cases: list[dict], output_path: str | Path) -> None:
    """Write generated cases in the runner's YAML configuration format."""
    Path(output_path).write_text(
        yaml.safe_dump({"cases": cases}, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
