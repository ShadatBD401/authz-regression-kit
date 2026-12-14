"""Standalone HTML report rendering with escaped, untrusted case data."""
from __future__ import annotations

from html import escape
from pathlib import Path

from .runner import CaseResult


def write_html_report(results: list[CaseResult], output: str | Path) -> None:
    """Write a self-contained HTML report; all dynamic values are HTML-escaped."""
    total = len(results)
    passed = sum(result.passed for result in results)
    failed = total - passed
    rows = []
    for result in results:
        status = "PASS" if result.passed else "FAIL"
        header_failures = ", ".join(result.header_failures) or "—"
        actual = "No response" if result.actual_status is None else str(result.actual_status)
        rows.append(
            "<tr>"
            f"<td>{escape(result.case_id)}</td>"
            f"<td>{escape(result.method)}</td>"
            f"<td><code>{escape(result.path)}</code></td>"
            f"<td>{result.expected_status}</td>"
            f"<td>{escape(actual)}</td>"
            f"<td>{escape(status)}</td>"
            f"<td>{escape(header_failures)}</td>"
            f"<td>{escape(result.message)}</td>"
            "</tr>"
        )

    document = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AuthZ Regression Report</title>
<style>
:root {{ color-scheme: light dark; font-family: system-ui, sans-serif; }}
body {{ max-width: 1200px; margin: 2rem auto; padding: 0 1rem; }}
.summary {{ display: flex; gap: 1rem; flex-wrap: wrap; }}
.metric {{ border: 1px solid #8886; border-radius: .6rem; padding: .8rem 1rem; }}
table {{ width: 100%; border-collapse: collapse; margin-top: 1.5rem; }}
th, td {{ text-align: left; border-bottom: 1px solid #8886; padding: .6rem; vertical-align: top; }}
code {{ overflow-wrap: anywhere; }}
</style>
</head>
<body>
<h1>Authorization Regression Report</h1>
<div class="summary">
<div class="metric"><strong>Total</strong><br>{total}</div>
<div class="metric"><strong>Passed</strong><br>{passed}</div>
<div class="metric"><strong>Failed</strong><br>{failed}</div>
</div>
<table>
<thead><tr><th>Case</th><th>Method</th><th>Path</th><th>Expected</th><th>Actual</th><th>Result</th><th>Header mismatches</th><th>Message</th></tr></thead>
<tbody>{''.join(rows)}</tbody>
</table>
<p>Reports contain status outcomes and case metadata only. They do not include response bodies or bearer tokens.</p>
</body>
</html>
"""
    Path(output).write_text(document, encoding="utf-8")
