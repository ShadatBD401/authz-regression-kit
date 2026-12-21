<div align="center">

# AuthZ Regression Kit

**Repeatable, configuration-driven authorization checks for APIs you own.**

[![CI](https://github.com/ShadatBD401/authz-regression-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/ShadatBD401/authz-regression-kit/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-2ea44f.svg)](LICENSE)
[![Lint: Ruff](https://img.shields.io/badge/Lint-Ruff-D7FF64.svg?logo=ruff&logoColor=black)](https://docs.astral.sh/ruff/)
[![Dependency audit: pip-audit](https://img.shields.io/badge/Dependency%20audit-pip--audit-blue.svg)](https://pypi.org/project/pip-audit/)

</div>

AuthZ Regression Kit turns expected API access-control behavior into version-controlled test cases. Define synthetic identities, endpoints, and expected HTTP outcomes once; run checks locally or in CI to catch authorization regressions before release.

> **Use only on systems you own or are explicitly authorized to test.** This is a regression-testing tool, not an internet scanner, exploitation framework, or vulnerability-discovery service.

## Key capabilities

- YAML-defined checks with explicit method, path, identity, and expected HTTP status.
- Credentials loaded from environment variables; no tokens in case files.
- Role-matrix expansion for cross-account checks across synthetic identities.
- OpenAPI 3.0/3.1 importer for operations explicitly annotated with `x-authz-regression`.
- JSON and standalone HTML reports; dynamic HTML values are escaped.
- Optional exact response-header assertions; reports expose mismatch names, not values.
- Exact hostname allow-list, HTTPS for non-loopback targets, GET/HEAD/OPTIONS only, no redirects, TLS verification enabled.
- CI test matrix, Ruff linting, pip-audit dependency scan, and Dependabot updates.

## How it works

![AuthZ Regression Kit workflow](docs/images/architecture.svg)

1. Define an expected authorization rule in YAML, or generate a starting point from annotated OpenAPI operations.
2. Supply synthetic test credentials through environment variables or CI secrets.
3. Run the CLI against an explicitly allow-listed environment.
4. Compare actual outcomes with the expected outcomes you authored.
5. Review JSON/HTML reports and fail the pipeline when a regression is detected.

## Quick start

Python 3.10 or newer:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

Set a synthetic token in the shell running the command:

```powershell
$env:TEST_USER_A_TOKEN = "your-synthetic-user-token"
```

Create a case:

```yaml
cases:
  - id: regular-user-denied-admin-route
    method: GET
    path: /api/admin/health
    role: TEST_USER_A_TOKEN
    expected_status: 403
    description: A regular user must not access an administrator-only route.
```

Run it:

```bash
authz-kit run cases.yaml \
  --base-url https://staging.example.test \
  --allow-host staging.example.test \
  --json-report authz-report.json \
  --html-report authz-report.html
```

The hostname must exactly match the base URL hostname. HTTPS is required for non-loopback targets. Redirects are not followed. See the [functional guide](docs/FUNCTIONAL_GUIDE.md) for the full walkthrough.

## Cross-account checks

```yaml
cases:
  - id: cross-account-profile
    method: GET
    path: /api/users/synthetic-user-b
    description: User A cannot read User B's profile; administrator can.
    role_matrix:
      - suffix: user-a
        role: TEST_USER_A_TOKEN
        expected_status: 403
      - suffix: administrator
        role: TEST_ADMIN_TOKEN
        expected_status: 200
```

The runner expands this into distinct checks. **Expected statuses are supplied by the maintainer**; the tool does not infer authorization policy. See [examples/role-matrix.yaml](examples/role-matrix.yaml).

## OpenAPI-assisted generation

The importer supports OpenAPI 3.0.x and 3.1.x YAML/JSON. It only converts operations explicitly annotated with `x-authz-regression`; it does not crawl a live API, fetch remote references, or guess expected status codes.

```bash
authz-kit generate-openapi openapi.yaml --output authz-cases.generated.yaml
```

Review generated YAML before execution. See [examples/openapi.yaml](examples/openapi.yaml).

Exit codes: `0` all checks matched; `1` a check failed or lacked a required credential; `2` invalid invocation/configuration.

## Workflow documentation and visual

The following five illustrations document the project's architecture, safe authorization workflow, and test-report experience. They are illustrative documentation assets; the generated HTML report is populated from real CLI execution results.

### 1. Architecture and data flow

![AuthZ Regression Kit architecture and data flow](docs/images/architecture.svg)

Shows how YAML/OpenAPI input is validated, executed through the restricted HTTP runner, checked against expected outcomes, and written to JSON/HTML reports.

### 2. Authorization workflow workspace

![Authorization workflow workspace](docs/images/workflow-editor.svg)

A visual representation of the authorization-check pipeline and its guardrails. It is documentation, not a claim that the project ships a drag-and-drop workflow editor.

### 3. Picture 3 — Interactive test report: Test execution dashboard

![Interactive test report — test execution dashboard](docs/images/report-dashboard-preview.svg)

Shows a summary of test outcomes and navigation through individual test cases. The generated HTML report provides working search, case selection, status navigation, and overview controls.

### 4. Case outcome report

![Case outcome report](docs/images/report-preview.svg)

Illustrates the case-level result and expected-versus-actual outcome presentation.

### 5. Test-plan detail report

![Test-plan detail report](docs/images/test-plan-detail-preview.svg)

Illustrates coverage and precondition sections alongside the action, data, expected result, actual result, and status detail table. Preconditions are labelled as not configured where the current YAML case schema does not define them.

For implementation details and an explanation of what is currently functional, see [Workflow and Report Dashboard](docs/WORKFLOW_AND_REPORTS.md). To capture a browser screenshot from an actual synthetic CLI run, manually run the [Report Preview workflow](.github/workflows/report-preview.yml) and download its HTML, JSON, and PNG artifacts from the Actions run.

## Security boundaries

- Only GET, HEAD, and OPTIONS are accepted.
- Exact hostname allow-list is required.
- HTTPS is required except for loopback addresses used by local demos.
- Redirect following is disabled; TLS verification is enabled.
- Credentials are read from environment variables.
- No crawling, fuzzing, endpoint discovery, or test-data creation.
- Automated tests should use the included synthetic API and fake credentials.

These controls reduce accidental risk; they do not grant authorization or replace a target-specific test plan. Read [SECURITY.md](SECURITY.md) and [SECURITY_AUDIT.md](SECURITY_AUDIT.md).

## Development and validation

```bash
python -m pip install -e ".[dev]"
pytest -q
ruff check .
```

CI runs on pushes and pull requests. The workflow tests Python 3.10–3.13 and runs Ruff plus pip-audit in the Python 3.12 job. The live CI badge above links to the latest workflow status.

## Documentation

- [Installation and Quick Start](docs/INSTALLATION.md)
- [Repository profile, GitHub About setup, release/package guidance, and contributor onboarding](PROJECT_PROFILE.md)

- [Workflow and report dashboard guide](docs/WORKFLOW_AND_REPORTS.md)
- [Functional guide](docs/FUNCTIONAL_GUIDE.md)
- [Architecture and design](docs/ARCHITECTURE.md)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Repository security review](SECURITY_AUDIT.md)
- [Changelog](CHANGELOG.md)

## Roadmap

- [x] YAML authorization regression cases
- [x] Annotated OpenAPI 3.x importer
- [x] Role-matrix expansion for cross-account scenarios
- [x] JSON and standalone HTML reporting
- [x] Optional response-header assertions
- [x] Host allow-list and read-only request restrictions
- [x] CI tests, linting, dependency audit, Dependabot
- [ ] Publish a reviewed stable release and package
- [ ] Add more local fixtures for object- and function-level authorization patterns
- [ ] Invite and onboard external contributors

## Contributing

Issues, documentation improvements, and focused pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first. Use synthetic data; never publish secrets, customer information, or private endpoints.

## License

MIT — see [LICENSE](LICENSE).
