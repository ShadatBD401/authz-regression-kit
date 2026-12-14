from pathlib import Path

import pytest

from authz_kit.report import write_html_report
from authz_kit.runner import CaseResult, load_cases


def test_html_report_escapes_untrusted_values(tmp_path):
    output = tmp_path / "report.html"
    result = CaseResult(
        case_id="safe-id",
        method="GET",
        path="/<script>alert(1)</script>",
        expected_status=200,
        actual_status=403,
        passed=False,
        message="<img src=x onerror=alert(1)>",
        header_failures=["X-Frame-Options"],
    )
    write_html_report([result], output)
    html = output.read_text(encoding="utf-8")
    assert "&lt;script&gt;" in html
    assert "&lt;img" in html
    assert "<script>" not in html
    assert "onerror=alert(1)" not in html


def test_html_report_contains_summary(tmp_path):
    output = tmp_path / "report.html"
    write_html_report([
        CaseResult("case-one", "GET", "/one", 200, 200, True, "Matched expectations")
    ], output)
    html = output.read_text(encoding="utf-8")
    assert "<strong>Total</strong><br>1" in html
    assert "<strong>Passed</strong><br>1" in html


def test_rejects_invalid_expected_headers(tmp_path):
    config = tmp_path / "cases.yaml"
    config.write_text("""cases:
  - id: bad-header
    method: GET
    path: /profile
    role: TOKEN
    expected_status: 200
    expected_headers:
      "Bad Header": value
""", encoding="utf-8")
    with pytest.raises(ValueError, match="expected_headers"):
        load_cases(config)


def test_accepts_expected_headers(tmp_path):
    config = tmp_path / "cases.yaml"
    config.write_text("""cases:
  - id: secure-header
    method: GET
    path: /profile
    role: TOKEN
    expected_status: 200
    expected_headers:
      X-Content-Type-Options: nosniff
""", encoding="utf-8")
    assert load_cases(config)[0]["expected_headers"] == {"X-Content-Type-Options": "nosniff"}
