"""Standalone, self-contained HTML authorization test dashboard."""
from __future__ import annotations

from datetime import datetime, timezone
from html import escape
from pathlib import Path

from .runner import CaseResult


def write_html_report(results: list[CaseResult], output: str | Path) -> None:
    """Write an interactive, self-contained dashboard with escaped case data."""
    total = len(results)
    passed = sum(result.passed for result in results)
    failed = total - passed
    skipped = 0  # The runner currently treats missing credentials as failures.
    pass_pct = round((passed / total) * 100) if total else 0
    fail_pct = round((failed / total) * 100) if total else 0
    request_pass = sum(result.actual_status is not None for result in results)
    request_fail = total - request_pass
    status_pass = sum(result.actual_status == result.expected_status for result in results if result.actual_status is not None)
    status_fail = sum(result.actual_status != result.expected_status for result in results if result.actual_status is not None)
    status_skip = total - request_pass
    header_pass = sum(result.headers_checked and result.actual_status is not None and not result.header_failures for result in results)
    header_fail = sum(result.headers_checked and result.actual_status is not None and bool(result.header_failures) for result in results)
    header_skip = total - header_pass - header_fail
    step_pass = request_pass + status_pass + header_pass
    step_fail = request_fail + status_fail + header_fail
    step_skip = status_skip + header_skip
    step_total = step_pass + step_fail + step_skip
    step_pass_pct = round(step_pass / step_total * 100) if step_total else 0
    step_fail_pct = round(step_fail / step_total * 100) if step_total else 0
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    cards: list[str] = []
    details: list[str] = []
    status_strip: list[str] = []
    for index, result in enumerate(results):
        status = "PASS" if result.passed else "FAIL"
        css_status = "pass" if result.passed else "fail"
        actual = "No response" if result.actual_status is None else str(result.actual_status)
        header_failures = ", ".join(result.header_failures) or "None"
        request_ok = result.actual_status is not None
        status_ok = request_ok and result.actual_status == result.expected_status
        header_ok = result.headers_checked and request_ok and not result.header_failures
        status_strip.append(
            f'<button class="status-square {css_status}" type="button" data-jump="{index}" '
            f'aria-label="Open {escape(result.case_id)}: {status}" title="{escape(result.case_id)} · {status}"></button>'
        )
        cards.append(
            f'<button class="case-row {css_status}" type="button" data-case="{index}" '
            f'aria-pressed="{"true" if index == 0 else "false"}">'
            f'<span class="case-name">{escape(result.case_id)}</span>'
            f'<span class="case-meta">{escape(result.method)} · {escape(result.path)}</span>'
            f'<span class="status-pill {css_status}">{status}</span></button>'
        )
        details.append(
            f'<article class="case-detail" data-detail="{index}" {"hidden" if index else ""}>'
            f'<div class="detail-heading"><div><p class="eyebrow">SELECTED TEST</p>'
            f'<h2>{escape(result.case_id)}</h2></div>'
            f'<span class="status-pill {css_status}">{status}</span></div>'
            f'<p class="description">{escape(result.message)}</p>'
            f'<div class="detail-grid">'
            f'<div><span>Method</span><strong>{escape(result.method)}</strong></div>'
            f'<div><span>Path</span><strong><code>{escape(result.path)}</code></strong></div>'
            f'<div><span>Expected status</span><strong>{result.expected_status}</strong></div>'
            f'<div><span>Actual status</span><strong>{escape(actual)}</strong></div>'
            f'<div><span>Header mismatches</span><strong>{escape(header_failures)}</strong></div>'
            f'<div><span>Evaluation</span><strong>{escape(status)}</strong></div>'
            f'</div><details class="info-block" open><summary>Test coverage <span>1 configured check</span></summary>'
            f'<p>{escape(result.method)} {escape(result.path)} · expected HTTP {result.expected_status}</p></details>'
            f'<details class="info-block"><summary>Preconditions <span>Not configured</span></summary>'
            f'<p>The current YAML case schema does not define setup or precondition steps. Prepare the synthetic identity and target environment before running the case.</p></details>'
            f'<h3>Test details · Execution steps</h3><div class="table-scroll"><table class="step-table">'
            f'<thead><tr><th>#</th><th>Action</th><th>Data</th><th>Expected result</th><th>Actual result</th><th>Status</th></tr></thead><tbody>'
            f'<tr><td>1</td><td>Send read-only request</td><td><code>{escape(result.method)} {escape(result.path)}</code></td>'
            f'<td>Receive HTTP response</td><td>{escape(actual)}</td><td><span class="status-pill {"pass" if request_ok else "fail"}">{"PASS" if request_ok else "FAIL"}</span></td></tr>'
            f'<tr><td>2</td><td>Compare authorization outcome</td><td>HTTP status</td>'
            f'<td>{result.expected_status}</td><td>{escape(actual)}</td><td><span class="status-pill {"pass" if status_ok else "fail" if request_ok else "skip"}">{"PASS" if status_ok else "FAIL" if request_ok else "SKIP"}</span></td></tr>'
            f'<tr><td>3</td><td>Evaluate response headers</td><td>{"Configured header assertions" if result.headers_checked else "No header assertions"}</td>'
            f'<td>{"Exact configured values" if result.headers_checked else "Not applicable"}</td><td>{escape(header_failures)}</td>'
            f'<td><span class="status-pill {"pass" if header_ok else "fail" if result.headers_checked and request_ok else "skip"}">{"PASS" if header_ok else "FAIL" if result.headers_checked and request_ok else "SKIP"}</span></td></tr>'
            f'</tbody></table></div></article>'
        )

    empty = '<p class="empty">No test cases were included in this report.</p>' if not results else ""
    first_detail = "".join(details) if details else ""
    document = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>AuthZ Regression Kit · Test Report</title>
<style>
:root {{ font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
  color: #202938; background: #f5f7fa; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; }}
.topbar {{ min-height: 58px; background: #202b3d; color: #f5f7fb; display:flex;
  align-items:center; justify-content:space-between; padding: 0 4vw; gap:1rem; }}
.brand {{ font-weight:750; letter-spacing:.01em; }} .brand small {{ display:block; color:#aeb9ca;
  font-size:.7rem; font-weight:500; }}
.run-meta {{ color:#cbd5e1; font-size:.82rem; }}
main {{ max-width:1440px; margin:0 auto; padding:28px 4vw 60px; }}
h1 {{ font-size:1.65rem; margin:.2rem 0 .35rem; }} .sub {{ color:#667085; margin:0 0 1.5rem; }}
.summary {{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; }}
.metric {{ background:white; border:1px solid #e3e8ef; border-radius:12px; padding:18px 20px; }}
.metric span {{ color:#697586; font-size:.82rem; }} .metric strong {{ display:block; font-size:1.8rem;
  margin-top:5px; font-variant-numeric:tabular-nums; }}
.metric.pass strong {{ color:#159765; }} .metric.fail strong {{ color:#d64c54; }}
.charts {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:14px; margin-top:14px; }}
.chart-card {{ background:white; border:1px solid #e3e8ef; border-radius:12px; padding:20px; }}
.chart-card h2 {{ font-size:1rem; margin:0 0 18px; }}
.chart-layout {{ display:flex; align-items:center; gap:24px; }}
.donut {{ width:116px; height:116px; flex:0 0 116px; border-radius:50%;
  background:conic-gradient(#1ca66d 0 {pass_pct}%, #d9535d {pass_pct}% {pass_pct + fail_pct}%, #3988d8 {pass_pct + fail_pct}% 100%);
  position:relative; }}
.donut:after {{ content:""; position:absolute; inset:20px; background:white; border-radius:50%; }}
.legend {{ display:grid; gap:9px; color:#596579; font-size:.86rem; }}
.legend span:before {{ content:""; display:inline-block; width:9px; height:9px; border-radius:2px;
  background:var(--swatch); margin-right:9px; }} .legend b {{ color:#263244; margin-left:5px; }}
.chart-note {{ color:#8490a0; font-size:.72rem; margin:14px 0 0; }}\n.chart-note {{ color:#8490a0; font-size:.72rem; margin:14px 0 0; }}
.content {{ display:grid; grid-template-columns:minmax(260px, .72fr) minmax(0, 1.8fr);
  gap:14px; margin-top:18px; align-items:start; }}
.panel {{ background:white; border:1px solid #e3e8ef; border-radius:12px; overflow:hidden; }}
.panel-head {{ padding:17px 18px; border-bottom:1px solid #e8edf3; }}
.panel-head h2 {{ font-size:1.05rem; margin:0 0 12px; }}
input[type=search] {{ width:100%; padding:10px 12px; border:1px solid #d8dee8; border-radius:8px;
  font:inherit; outline-color:#4387e8; }}
.case-list {{ padding:6px; max-height:640px; overflow:auto; }}
.case-row {{ width:100%; text-align:left; border:0; border-radius:8px; background:white; padding:12px;
  display:grid; grid-template-columns:1fr auto; gap:5px 10px; cursor:pointer; color:inherit; }}
.case-row:hover,.case-row[aria-pressed=true] {{ background:#f0f5fb; }}
.case-name {{ font-weight:650; overflow-wrap:anywhere; }} .case-meta {{ grid-column:1; color:#778296;
  font-size:.78rem; overflow-wrap:anywhere; }} .status-pill {{ display:inline-block; border-radius:99px;
  padding:4px 9px; font-size:.72rem; font-weight:750; height:max-content; }}
.status-pill.pass {{ color:#08764b; background:#dcf6e9; }} .status-pill.fail {{ color:#b52d38; background:#fde6e7; }}
.case-row .status-pill {{ grid-column:2; grid-row:1 / span 2; align-self:center; }}
.detail-wrap {{ padding:22px; min-height:300px; }} .detail-heading {{ display:flex; justify-content:space-between;
  gap:12px; align-items:center; }} .eyebrow {{ color:#8a95a5; font-size:.68rem; letter-spacing:.12em;
  font-weight:750; margin:0 0 5px; }} .detail-heading h2 {{ font-size:1.25rem; margin:0; overflow-wrap:anywhere; }}
.description {{ color:#667085; }} .detail-grid {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr));
  border:1px solid #e8edf3; border-radius:9px; overflow:hidden; margin:20px 0; }}
.detail-grid div {{ padding:12px; border-bottom:1px solid #e8edf3; min-width:0; }}
.detail-grid div:nth-child(odd) {{ border-right:1px solid #e8edf3; }}
.detail-grid span {{ display:block; color:#8490a0; font-size:.73rem; margin-bottom:5px; }}
.detail-grid strong {{ font-size:.88rem; overflow-wrap:anywhere; }}
.detail-wrap h3 {{ font-size:.95rem; }} .steps {{ list-style:none; padding:0; margin:12px 0 0; }}
.steps li {{ display:flex; align-items:center; gap:12px; padding:11px 0; border-top:1px solid #edf0f4; }}
.steps li>span {{ width:25px; height:25px; display:grid; place-items:center; border-radius:50%;
  background:#e7f7ef; color:#138253; font-weight:750; font-size:.8rem; }}
.steps li.failed>span {{ background:#fdebed; color:#bf3e48; }}
.steps li.skipped>span {{ background:#eaf0f6; color:#64748b; }}
.steps small {{ display:block; color:#7a8696; margin-top:3px; overflow-wrap:anywhere; }}
footer {{ color:#8490a0; font-size:.78rem; margin-top:22px; }}
.empty {{ color:#778296; padding:18px; }} [hidden] {{ display:none !important; }}
.top-actions{{display:flex;align-items:center;gap:10px;flex-wrap:wrap}}.top-actions button,.detail-nav button{{border:1px solid #536176;background:#2b3a50;color:#f8fafc;border-radius:7px;padding:8px 12px;cursor:pointer;font:inherit;font-size:.8rem}}.top-actions button:hover,.detail-nav button:hover{{background:#3a4c65}}.report-meta{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:16px 0}}.report-meta div{{background:white;border:1px solid #e3e8ef;border-radius:9px;padding:14px}}.report-meta span{{display:block;color:#778296;font-size:.74rem;margin-bottom:5px}}.report-meta strong{{font-size:.9rem;overflow-wrap:anywhere}}.status-strip{{display:flex;gap:7px;align-items:center;flex-wrap:wrap;padding:12px 0;border-bottom:1px solid #e0e6ee}}.status-square{{width:25px;height:25px;border:0;border-radius:5px;cursor:pointer}}.status-square.pass{{background:#1ca66d}}.status-square.fail{{background:#d9535d}}.detail-nav{{display:flex;align-items:center;gap:8px;justify-content:flex-end;margin-bottom:18px}}.detail-nav button{{background:#f7f9fc;color:#334155;border-color:#d8e0ea}}.detail-nav button:disabled{{opacity:.45;cursor:not-allowed}}.info-block{{border:1px solid #e3e8ef;border-radius:8px;margin:10px 0;overflow:hidden}}.info-block summary{{padding:12px 14px;cursor:pointer;font-weight:650;display:flex;justify-content:space-between}}.info-block summary span{{font-size:.76rem;color:#64748b;font-weight:500}}.info-block p{{padding:0 14px 12px;margin:0;color:#667085;font-size:.88rem}}.table-scroll{{overflow-x:auto}}.step-table{{width:100%;border-collapse:collapse;font-size:.82rem}}.step-table th,.step-table td{{padding:11px 9px;border-top:1px solid #e8edf3;text-align:left;vertical-align:top}}.step-table th{{background:#f7f9fc;color:#526176;white-space:nowrap}}.step-table code{{overflow-wrap:anywhere}}.status-pill.skip{{color:#526176;background:#e9eef5}}.case-detail[hidden]{{display:none}}@media print{{.topbar{{background:white;color:#111;border-bottom:1px solid #ddd}}.topbar .brand small,.run-meta{{color:#555}}.top-actions button,.detail-nav,.panel-head input,.status-strip{{display:none!important}}body{{background:white}}main{{max-width:none;padding:10px}}.content{{grid-template-columns:1fr}}.panel{{break-inside:avoid}}.case-list{{max-height:none}}.case-detail[hidden]{{display:block!important}}.report-meta{{break-inside:avoid}}}}@media(max-width:800px){{.report-meta{{grid-template-columns:1fr}}.top-actions{{align-items:flex-start}}.detail-nav{{justify-content:flex-start;flex-wrap:wrap}}.step-table{{min-width:720px}}}}
@media(max-width:800px) {{{{ .charts,.content {{{{ grid-template-columns:1fr; }}}} .summary {{{{ grid-template-columns:1fr; }}}}
  .topbar {{{{ padding:12px 5vw; align-items:flex-start; flex-direction:column; }}}} main {{{{ padding:22px 5vw; }}}} }}}}
</style>
</head>
<body>
<header class="topbar"><div class="brand">AuthZ Regression Kit<small>Authorization test report</small></div>
<div class="top-actions"><div class="run-meta">Generated {generated}</div><button id="overview-toggle" type="button">Hide overview</button><button id="print-report" type="button">Export / Print PDF</button></div></header>
<main>
<h1>Test Report</h1><p class="sub">Execution summary and per-case authorization outcomes.</p>
<section class="summary" aria-label="Test summary">
<div class="metric"><span>Total tests</span><strong>{total}</strong></div>
<div class="metric pass"><span>Passed</span><strong>{passed}</strong></div>
<div class="metric fail"><span>Failed</span><strong>{failed}</strong></div>
</section>
<section class="charts" aria-label="Outcome charts">
<div class="chart-card"><h2>Tests</h2><div class="chart-layout"><div class="donut" role="img"
aria-label="{passed} passed, {failed} failed, {skipped} skipped"></div><div class="legend">
<span style="--swatch:#1ca66d">Pass <b>{passed}</b></span>
<span style="--swatch:#d9535d">Fail <b>{failed}</b></span>
<span style="--swatch:#3988d8">Skip <b>{skipped}</b></span></div></div></div>
<div class="chart-card"><h2>Steps ({step_total})</h2><div class="chart-layout"><div class="donut" role="img"
aria-label="{step_pass} passed, {step_fail} failed, {step_skip} skipped steps" style="background:conic-gradient(#1ca66d 0 {step_pass_pct}%, #d9535d {step_pass_pct}% {step_pass_pct + step_fail_pct}%, #3988d8 {step_pass_pct + step_fail_pct}% 100%)"></div><div class="legend">
<span style="--swatch:#1ca66d">Pass <b>{step_pass}</b></span>
<span style="--swatch:#d9535d">Fail <b>{step_fail}</b></span>
<span style="--swatch:#3988d8">Skip <b>{step_skip}</b></span></div></div><p class="chart-note">Each case has request and status checks; header evaluation is skipped unless configured.</p></div>
</section>
<section class="report-meta" id="report-overview"><div><span>Report generated</span><strong>{generated}</strong></div><div><span>Test plan</span><strong>Authorization regression run</strong></div><div><span>Test cases</span><strong>{total}</strong></div></section>
<nav class="status-strip" aria-label="Test case status navigation">{''.join(status_strip)}</nav>
<section class="content" id="report-content">
<div class="panel" id="test-list-panel"><div class="panel-head"><h2>Tests ({total})</h2>
<input id="case-search" type="search" placeholder="Search test cases…" aria-label="Search test cases"></div>
<div class="case-list" id="case-list">{''.join(cards)}{empty}</div></div>
<div class="panel detail-wrap" id="detail-panel"><div class="detail-nav"><button id="previous-case" type="button" disabled>‹ Previous</button><span id="case-position">{"0" if not total else "1"} of {total}</span><button id="next-case" type="button" {"disabled" if total < 2 else ""}>Next ›</button><button id="list-toggle" type="button">Hide test list</button></div>{first_detail or empty}</div>
</section>
<footer>Generated locally by AuthZ Regression Kit. This report contains case metadata and outcomes only;
it does not include response bodies or bearer-token values. Missing credentials are failures, not skips,
in the current runner.</footer>
</main>
<script>
(() => {{
  const rows = [...document.querySelectorAll(".case-row")];
  const details = [...document.querySelectorAll(".case-detail")];
  const search = document.getElementById("case-search");
  const position = document.getElementById("case-position");
  const previous = document.getElementById("previous-case");
  const next = document.getElementById("next-case");
  let selected = rows.length ? 0 : -1;
  function select(index) {{
    if (index < 0 || index >= rows.length) return;
    selected = index;
    rows.forEach((row, i) => row.setAttribute("aria-pressed", String(i === index)));
    details.forEach((detail, i) => {{ detail.hidden = i !== index; }});
    position.textContent = String(index + 1) + " of " + String(rows.length);
    previous.disabled = index === 0;
    next.disabled = index === rows.length - 1;
  }}
  rows.forEach((row, index) => row.addEventListener("click", () => select(index)));
  document.querySelectorAll("[data-jump]").forEach(button => button.addEventListener("click", () => select(Number(button.dataset.jump))));
  previous.addEventListener("click", () => select(selected - 1));
  next.addEventListener("click", () => select(selected + 1));
  document.getElementById("print-report").addEventListener("click", () => window.print());
  document.getElementById("overview-toggle").addEventListener("click", event => {{
    const overview = document.getElementById("report-overview");
    overview.hidden = !overview.hidden;
    event.currentTarget.textContent = overview.hidden ? "Show overview" : "Hide overview";
  }});
  document.getElementById("list-toggle").addEventListener("click", event => {{
    const panel = document.getElementById("test-list-panel");
    panel.hidden = !panel.hidden;
    event.currentTarget.textContent = panel.hidden ? "Show test list" : "Hide test list";
  }});
  search.addEventListener("input", () => {{
    const term = search.value.toLowerCase();
    rows.forEach(row => {{ row.hidden = !row.textContent.toLowerCase().includes(term); }});
    const visible = rows.findIndex(row => !row.hidden);
    if (visible >= 0) select(visible);
  }});
}})();
</script>
</body></html>
"""
    Path(output).write_text(document, encoding="utf-8")
