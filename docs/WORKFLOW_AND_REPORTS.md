# Workflow and Report Dashboard

This guide maps the visual references to the functionality that AuthZ Regression Kit actually executes. The diagrams are repository-hosted SVG illustrations based on the visual references supplied for this project. They are design/documentation assets, not screenshots of a live web application.

## Workflow view

## Five-image visual reference set

### Architecture and execution data flow

![Architecture diagram](images/architecture.svg)

### Workflow workspace

![Workflow workspace reference](images/workflow-editor.svg)

This is a visual explanation of the safe CLI pipeline. It does not mean the repository contains a visual node editor, live API tester, API gateway, or deploy/activate function.

### Test execution dashboard

![Test execution dashboard](images/report-dashboard-preview.svg)

### Case-level outcome report

![Case outcome report](images/report-preview.svg)

### Test-plan detail and execution-step table

![Test-plan detail report](images/test-plan-detail-preview.svg)

### CLI terminal output

![Terminal output preview](images/terminal-report.svg)

These SVGs are original illustrations with fictional sample values. The generated HTML report, unlike the SVG previews, is populated from actual run results.


![Authorization workflow illustration](images/workflow-editor.svg)

The visual sequence represents the CLI execution pipeline, not a drag-and-drop policy editor. A test run proceeds through:

1. **Identity selection** — a case selects an environment-variable name; the bearer token is read at runtime and is never written into the report.
2. **Request validation and dispatch** — the runner validates the exact hostname allow-list, HTTPS requirement for non-loopback targets, and the allowed read-only methods: GET, HEAD, and OPTIONS. Redirects are disabled and TLS verification remains enabled.
3. **Expectation evaluation** — the actual HTTP status is compared with the expected status supplied by the test author. Optional exact response-header assertions are checked too.
4. **Report generation** — the CLI writes JSON and, when requested, a self-contained HTML report.

### Configuration example

~~~yaml
cases:
  - id: user-a-cannot-read-user-b
    method: GET
    path: /api/users/synthetic-user-b
    role: TEST_USER_A_TOKEN
    expected_status: 403
    expected_headers:
      X-Content-Type-Options: nosniff
~~~

The expected result is application-specific and must be chosen by the maintainer. The tool does not infer policy.

## Test report dashboard

![HTML report dashboard preview](images/report-dashboard-preview.svg)

The --html-report output is a real, standalone HTML document generated from the run's CaseResult objects. It includes:

- Total, passed, and failed case counts.
- Pass/fail/skip totals for execution steps. Each case contributes request-dispatch and status-comparison steps; a response-header step is included only when header assertions are configured. A step is skipped when its prerequisite response is unavailable or the header assertion is not configured. Test cases themselves are currently pass or fail; missing credentials are failures.
- A test list with pass/fail labels.
- Search filtering and case selection in the browser.
- Selected-case details: method, path, expected status, actual status, header mismatch names, and per-case request, status-comparison, and optional header-evaluation states.
- A generated-at timestamp.

The report interface also provides a clickable status strip, previous/next test navigation, a hide/show test-list control, an overview toggle, expandable Test Coverage and Preconditions sections, a step table with Action / Data / Expected Result / Actual Result / Status columns, and a browser print action for saving to PDF.

Coverage details are derived from the configured case method, path, and expected status. Preconditions are explicitly labelled as not configured because the current YAML schema has no precondition model. The report intentionally does not claim assignees, fix versions, environments, milestones, or historical trends: those data are not collected by the current runner. It does not show per-step timing, response bodies, bearer tokens, or actual values of mismatched response headers.

### Generate the dashboard

~~~bash
authz-kit run examples/cases.yaml \
  --base-url http://127.0.0.1:8080 \
  --allow-host 127.0.0.1 \
  --json-report results/authz-report.json \
  --html-report results/authz-report.html
~~~

Open results/authz-report.html in a browser. No web server, JavaScript package, or external asset is required.

## Deliberate scope differences from the visual references

The reference editor includes API update operations such as PUT. AuthZ Regression Kit intentionally rejects mutating methods and is not an API gateway, workflow orchestration service, cache manager, or production API tester. It does not currently ship a graphical node editor, live API tester panel, activate/deploy action, skipped test cases, or per-step timing. The HTML report does show skipped execution steps when a stage is not applicable. These are not silently represented as implemented functionality.

For the full YAML schema, OpenAPI import, CI usage, exit codes, and troubleshooting, see [Functional Guide](FUNCTIONAL_GUIDE.md) and [Architecture and Design](ARCHITECTURE.md).
