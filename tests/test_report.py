from authz_kit.report import write_html_report
from authz_kit.runner import CaseResult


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
    assert "<script>alert(1)</script>" not in html
    assert "<img src=x onerror=alert(1)>" not in html


def test_html_report_contains_dashboard_summary_and_filters(tmp_path):
    output = tmp_path / "report.html"
    write_html_report([
        CaseResult("case-one", "GET", "/one", 200, 200, True, "Matched expectations", headers_checked=True),
        CaseResult("case-two", "HEAD", "/two", 403, 200, False, "Mismatch", ["X-Frame-Options"], True),
    ], output)
    html = output.read_text(encoding="utf-8")
    assert "<span>Total tests</span><strong>2</strong>" in html
    assert "<span>Passed</span><strong>1</strong>" in html
    assert "<span>Failed</span><strong>1</strong>" in html
    assert "Steps (6)" in html
    assert 'aria-label="4 passed, 2 failed, 0 skipped steps"' in html
    assert "Evaluation stages" not in html
    assert "case-search" in html
    assert "Execution steps" in html
    assert "Missing credentials are failures, not skips" in html


def test_html_report_handles_empty_results(tmp_path):
    output = tmp_path / "empty.html"
    write_html_report([], output)
    html = output.read_text(encoding="utf-8")
    assert "No test cases were included" in html
    assert "0 passed, 0 failed, 0 skipped" in html


def test_html_report_has_test_plan_navigation_and_print_controls(tmp_path):
    output = tmp_path / "report.html"
    write_html_report([
        CaseResult("case-one", "GET", "/one", 200, 200, True, "Matched expectations"),
        CaseResult("case-two", "HEAD", "/two", 403, 200, False, "Mismatch"),
    ], output)
    html = output.read_text(encoding="utf-8")
    assert "Test coverage" in html
    assert "Preconditions" in html
    assert "Action" in html and "Expected result" in html and "Actual result" in html
    assert "data-jump=\"0\"" in html and "data-jump=\"1\"" in html
    assert "previous-case" in html and "next-case" in html
    assert "window.print()" in html
    assert "Hide overview" in html
    assert "The current YAML case schema does not define setup or precondition steps" in html
