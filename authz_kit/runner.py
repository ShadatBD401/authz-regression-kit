"""Safe authorization expectation runner."""
from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from urllib.parse import urlparse

import httpx
import yaml

ALLOWED_METHODS = {"GET", "HEAD", "OPTIONS"}
_CASE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_ENV_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_HEADER_NAME = re.compile(r"^[!#$%&'*+.^_`|~0-9A-Za-z-]+$")


@dataclass
class CaseResult:
    case_id: str
    method: str
    path: str
    expected_status: int
    actual_status: int | None
    passed: bool
    message: str
    header_failures: list[str] = field(default_factory=list)
    headers_checked: bool = False


def load_cases(path: str | Path) -> list[dict]:
    """Load, expand, and strictly validate a YAML case file before requests."""
    try:
        raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise ValueError(f"Unable to read valid YAML configuration: {type(exc).__name__}") from exc

    if not isinstance(raw, dict):
        raise ValueError("Configuration root must be a YAML mapping.")
    cases = raw.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("Configuration must contain a non-empty 'cases' list.")

    expanded: list[dict] = []
    for index, case in enumerate(cases, start=1):
        if not isinstance(case, dict):
            raise ValueError(f"Case {index} must be a mapping.")
        base_id = case.get("id")
        if not isinstance(base_id, str) or not _CASE_ID.fullmatch(base_id):
            raise ValueError(f"Case {index}: id must be 1-128 safe characters.")

        if "role_matrix" not in case:
            expanded.append(case)
            continue
        if "role" in case or "expected_status" in case:
            raise ValueError(
                f"{base_id}: role_matrix cannot be combined with top-level role or expected_status."
            )
        matrix = case["role_matrix"]
        if not isinstance(matrix, list) or not matrix:
            raise ValueError(f"{base_id}: role_matrix must be a non-empty list.")
        for variant_index, variant in enumerate(matrix, start=1):
            if not isinstance(variant, dict) or not {"suffix", "role", "expected_status"}.issubset(variant):
                raise ValueError(
                    f"{base_id}: role_matrix entry {variant_index} requires suffix, role, and expected_status."
                )
            suffix = variant["suffix"]
            if not isinstance(suffix, str) or not _CASE_ID.fullmatch(suffix):
                raise ValueError(f"{base_id}: role_matrix suffix must be 1-128 safe characters.")
            generated_id = f"{base_id}-{suffix}"
            if not _CASE_ID.fullmatch(generated_id):
                raise ValueError(f"{base_id}: generated role-matrix case id exceeds 128 safe characters.")
            generated = {key: value for key, value in case.items() if key != "role_matrix"}
            generated["id"] = generated_id
            generated["role"] = variant["role"]
            generated["expected_status"] = variant["expected_status"]
            if "expected_headers" in variant:
                generated["expected_headers"] = variant["expected_headers"]
            expanded.append(generated)

    seen: set[str] = set()
    required = {"id", "method", "path", "role", "expected_status"}
    for index, case in enumerate(expanded, start=1):
        if not required.issubset(case):
            raise ValueError(
                f"Case {index} must contain: {', '.join(sorted(required))}"
            )

        case_id = case["id"]
        if case_id in seen:
            raise ValueError(f"Duplicate case id: {case_id}")
        seen.add(case_id)

        method = case["method"]
        if not isinstance(method, str) or method.upper() not in ALLOWED_METHODS:
            raise ValueError(f"{case_id}: method must be one of {', '.join(sorted(ALLOWED_METHODS))}.")

        case_path = case["path"]
        if (
            not isinstance(case_path, str)
            or not case_path.startswith("/")
            or case_path.startswith("//")
            or "\\" in case_path
            or "?" in case_path
            or "#" in case_path
            or any(ord(char) < 32 or ord(char) == 127 for char in case_path)
        ):
            raise ValueError(f"{case_id}: path must be an absolute URL path without query or fragment.")

        role = case["role"]
        if not isinstance(role, str) or not _ENV_NAME.fullmatch(role):
            raise ValueError(f"{case_id}: role must be a valid environment-variable name.")

        status = case["expected_status"]
        if isinstance(status, bool) or not isinstance(status, int) or not 100 <= status <= 599:
            raise ValueError(f"{case_id}: expected_status must be an HTTP status integer (100-599).")

        expected_headers = case.get("expected_headers", {})
        if not isinstance(expected_headers, dict):
            raise ValueError(f"{case_id}: expected_headers must be a mapping.")
        for name, value in expected_headers.items():
            if (
                not isinstance(name, str)
                or not _HEADER_NAME.fullmatch(name)
                or not isinstance(value, str)
                or any((ord(char) < 32 and char != "\t") or ord(char) == 127 for char in value)
                or "\r" in value
                or "\n" in value
            ):
                raise ValueError(f"{case_id}: expected_headers must contain valid header names and safe string values.")

    return expanded


def _normalize_hostname(hostname: str) -> str:
    """Normalize DNS names for exact allow-list comparison."""
    value = hostname.rstrip(".").lower()
    if not value:
        raise ValueError("Hostname must not be empty.")
    try:
        return value.encode("idna").decode("ascii")
    except UnicodeError as exc:
        raise ValueError("Hostname is not valid IDNA.") from exc


def _validate_target(base_url: str, allowed_hosts: set[str]) -> str:
    if (
        not isinstance(base_url, str)
        or not base_url
        or base_url != base_url.strip()
        or any(ord(char) < 33 or ord(char) == 127 or char == "\\" for char in base_url)
    ):
        raise ValueError("Base URL must be a non-empty URL without whitespace or control characters.")
    try:
        parsed = urlparse(base_url)
        hostname = parsed.hostname
        _ = parsed.port
    except ValueError as exc:
        raise ValueError("Base URL contains an invalid host or port.") from exc

    if parsed.scheme not in {"http", "https"} or not hostname:
        raise ValueError("Base URL must be an absolute http:// or https:// URL.")
    if parsed.username is not None or parsed.password is not None or parsed.query or parsed.fragment:
        raise ValueError("Base URL must not contain credentials, query, or fragment.")
    if not allowed_hosts:
        raise ValueError("At least one exact allowed hostname is required.")

    normalized_host = _normalize_hostname(hostname)
    normalized_allowed = {_normalize_hostname(host) for host in allowed_hosts}
    if normalized_host not in normalized_allowed:
        raise ValueError(
            f"Host '{hostname}' is not allow-listed. "
            "Pass --allow-host with the exact hostname you are authorized to test."
        )

    if parsed.scheme != "https" and normalized_host not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("Plain HTTP is permitted only for local loopback targets.")
    return base_url.rstrip("/")


def run_cases(config_path: str | Path, base_url: str, allowed_hosts: set[str]) -> list[CaseResult]:
    cases = load_cases(config_path)
    base = _validate_target(base_url, allowed_hosts)
    results: list[CaseResult] = []
    timeout = httpx.Timeout(10.0, connect=5.0)
    with httpx.Client(timeout=timeout, follow_redirects=False, verify=True) as client:
        for case in cases:
            token = os.getenv(case["role"])
            if not token:
                results.append(CaseResult(
                    case["id"], case["method"].upper(), case["path"],
                    case["expected_status"], None, False,
                    f"Missing environment variable: {case['role']}",
                ))
                continue
            try:
                response = client.request(
                    case["method"].upper(),
                    base + case["path"],
                    headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
                )
                actual = response.status_code
                expected_headers = case.get("expected_headers", {})
                header_failures = [
                    name for name, expected in expected_headers.items()
                    if response.headers.get(name) != expected
                ]
                status_matches = actual == case["expected_status"]
                passed = status_matches and not header_failures
                message = "Matched expectations" if passed else "Response did not match expectations"
                results.append(CaseResult(
                    case["id"], case["method"].upper(), case["path"],
                    case["expected_status"], actual, passed, message, header_failures,
                    bool(expected_headers),
                ))
            except httpx.HTTPError as exc:
                results.append(CaseResult(
                    case["id"], case["method"].upper(), case["path"],
                    case["expected_status"], None, False, f"HTTP error: {type(exc).__name__}",
                ))
    return results


def write_json_report(results: list[CaseResult], output: str | Path) -> None:
    payload = {
        "summary": {
            "total": len(results),
            "passed": sum(result.passed for result in results),
            "failed": sum(not result.passed for result in results),
        },
        "results": [asdict(result) for result in results],
    }
    Path(output).write_text(json.dumps(payload, indent=2), encoding="utf-8")
