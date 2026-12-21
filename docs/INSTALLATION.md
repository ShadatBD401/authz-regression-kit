# Installation and Quick Start

AuthZ Regression Kit is a Python CLI for repeatable authorization regression checks against APIs you own or are explicitly authorized to test.

## Requirements

- Python 3.10 or newer
- Access to a local test API or an explicitly authorized staging environment
- Synthetic test identities and credentials

## Install from source

Until a version is published and verified on PyPI, install from the GitHub repository:

```bash
git clone https://github.com/ShadatBD401/authz-regression-kit.git
cd authz-regression-kit
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install the CLI and development tools:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
authz-kit --help
```

A PyPI installation command will be documented here only after the package has actually been published and verified. The distribution name is `authz-regression-kit`; the executable is `authz-kit`.

## Run the local synthetic demo

Start the included mock API in one terminal:

```bash
python examples/mock_api.py
```

In a second terminal, activate the same virtual environment and set the synthetic credential:

```powershell
$env:TEST_USER_A_TOKEN = "demo-user-token"
```

Run the sample checks and generate both report formats:

```bash
authz-kit run examples/cases.yaml --base-url http://127.0.0.1:8080 --allow-host 127.0.0.1 --json-report results/authz-report.json --html-report results/authz-report.html
```

Open `results/authz-report.html` in a browser. The report is a standalone HTML file and does not require a web server or external JavaScript assets.

## Generate cases from OpenAPI

The importer reads local OpenAPI 3.0/3.1 YAML or JSON files and imports only operations explicitly annotated with `x-authz-regression`:

```bash
authz-kit generate-openapi examples/openapi.yaml --output generated-cases.yaml
```

Review the generated YAML and confirm every expected status against the application's documented authorization policy before running it.

## Configure an authorized target

Use synthetic credentials stored in environment variables or encrypted CI secrets. The `role` field in a case is an environment-variable name, never a literal token.

For non-loopback targets, use HTTPS and provide the exact hostname in `--allow-host`:

```bash
authz-kit run cases.yaml --base-url https://staging.example.test --allow-host staging.example.test --html-report authz-report.html
```

The runner intentionally permits only GET, HEAD, and OPTIONS; does not follow redirects; and verifies TLS certificates. It does not crawl, fuzz, discover endpoints, or infer the correct authorization policy.

## Run the project checks

```bash
pytest -q
ruff check .
python -m pip install build
python -m build
```

For complete case syntax, role matrices, header assertions, CI usage, exit codes, and troubleshooting, see the [Functional Guide](FUNCTIONAL_GUIDE.md) and [Workflow and Report Dashboard](WORKFLOW_AND_REPORTS.md).

## Troubleshooting

- **Command not found:** confirm the virtual environment is active and reinstall with `python -m pip install -e ".[dev]"`.
- **Missing credential:** set the environment variable named by the case's `role` field in the same shell that runs the CLI.
- **Host is not allow-listed:** `--allow-host` must exactly match the base URL hostname.
- **HTTP rejected:** plain HTTP is limited to loopback addresses; use HTTPS for staging or remote targets.
- **Unexpected status:** confirm the synthetic identity, endpoint, fixture state, and expected policy with the API owner.

Use this toolkit only on systems you own or have explicit permission to test. Never commit credentials, customer data, or private API responses.
