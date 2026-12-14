# Workflow and Report Dashboard

This guide maps the visual references to the functionality that AuthZ Regression Kit actually executes. The diagrams are repository-hosted SVG illustrations based on the visual references supplied for this project. They are design/documentation assets, not screenshots of a live web application.

## Workflow view

## Workflow documentation and visual

The five illustrations below document the project architecture, authorization workflow, and interactive test-report experience. They are visual documentation assets, not screenshots of a live web application. The generated HTML report is populated from actual CLI results.

### 1. Architecture and data flow

![Architecture and data flow](images/architecture.svg)

### 2. Authorization workflow workspace

![Authorization workflow workspace](images/workflow-editor.svg)

This illustrates the restricted CLI workflow. It does not represent a shipped drag-and-drop editor or API gateway.

### 3. Picture 3 — Interactive test report: Test execution dashboard

![Interactive test report dashboard](images/report-dashboard-preview.svg)

The generated report implements searchable test selection, status navigation, overview controls, and case-level detail.

### 4. Case outcome report

![Case outcome report](images/report-preview.svg)

### 5. Test-plan detail report

![Test-plan detail report](images/test-plan-detail-preview.svg)

This illustrates the coverage/precondition sections and execution detail table. Preconditions are explicitly marked as not configured because the current YAML schema does not define them.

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
