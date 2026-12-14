"""Safe authorization expectation runner."""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import urlparse

import httpx
import yaml

ALLOWED_METHODS = {"GET", "HEAD", "OPTIONS"}


@dataclass
class CaseResult:
    case_id: str
    method: str
    path: str
    expected_status: int
    actual_status: int | None
    passed: bool
    message: str


def load_cases(path: str | Path) -> list[dict]:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    cases = raw.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("Configuration must contain a non-empty 'cases' list.")
    seen = set()
    for case in cases:
        required = {"id", "method", "path", "role", "expected_status"}
        if not isinstance(case, dict) or not required.issubset(case):
            raise ValueError(f"Each case must contain: {', '.join(sorted(required))}")
        if case["id"] in seen:
            raise ValueError(f"Duplicate case id: {case['id']}")
        seen.add(case["id"])
        method = str(case["method"]).upper()
        if method not in ALLOWED_METHODS:
            raise ValueError(f"{case['id']}: method {method} is not allowed.")
        if not str(case["path"]).startswith("/") or str(case["path"]).startswith("//"):
            raise ValueError(f"{case['id']}: path must be an absolute URL path.")
        status = case["expected_status"]
        if not isinstance(status, int) or not 100 <= status <= 599:
            raise ValueError(f"{case['id']}: expected_status must be an HTTP status integer.")
    return cases


def _validate_target(base_url: str, allowed_hosts: set[str]) -> str:
    parsed = urlparse(base_url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Base URL must be an absolute http:// or https:// URL.")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("Base URL must not contain credentials, query, or fragment.")
    if parsed.hostname not in allowed_hosts:
        raise ValueError(
            f"Host '{parsed.hostname}' is not allow-listed. "
            "Pass --allow-host with the exact hostname you are authorized to test."
        )
    if parsed.scheme != "https" and parsed.hostname not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("Plain HTTP is permitted only for local loopback targets.")
    return base_url.rstrip("/")


def run_cases(config_path: str | Path, base_url: str, allowed_hosts: set[str]) -> list[CaseResult]:
    cases = load_cases(config_path)
    base = _validate_target(base_url, allowed_hosts)
    results: list[CaseResult] = []
    timeout = httpx.Timeout(10.0, connect=5.0)
    with httpx.Client(timeout=timeout, follow_redirects=False, verify=True) as client:
        for case in cases:
            token = os.getenv(str(case["role"]))
            if not token:
                results.append(CaseResult(
                    str(case["id"]), str(case["method"]), str(case["path"]),
                    int(case["expected_status"]), None, False,
                    f"Missing environment variable: {case['role']}",
                ))
                continue
            try:
                response = client.request(
                    str(case["method"]).upper(),
                    base + str(case["path"]),
                    headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
                )
                actual = response.status_code
                passed = actual == int(case["expected_status"])
                results.append(CaseResult(
                    str(case["id"]), str(case["method"]).upper(), str(case["path"]),
                    int(case["expected_status"]), actual, passed,
                    "Matched expectation" if passed else "Status did not match expectation",
                ))
            except httpx.HTTPError as exc:
                results.append(CaseResult(
                    str(case["id"]), str(case["method"]).upper(), str(case["path"]),
                    int(case["expected_status"]), None, False, f"HTTP error: {type(exc).__name__}",
                ))
    return results


def write_json_report(results: list[CaseResult], output: str | Path) -> None:
    payload = {
        "summary": {
            "total": len(results),
            "passed": sum(r.passed for r in results),
            "failed": sum(not r.passed for r in results),
        },
        "results": [asdict(result) for result in results],
    }
    Path(output).write_text(json.dumps(payload, indent=2), encoding="utf-8")
