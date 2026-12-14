# Quick Start Guide

This guide runs the included synthetic mock API locally.

## 1. Install

Python 3.10+ is required.

~~~bash
git clone https://github.com/ShadatBD401/authz-regression-kit.git
cd authz-regression-kit
python -m venv .venv
~~~

Activate the environment:
- PowerShell: .\.venv\Scripts\Activate.ps1
- macOS/Linux: source .venv/bin/activate

Then install:

~~~bash
python -m pip install --upgrade pip
pip install -e ".[dev]"
~~~

## 2. Start the mock service

Terminal 1:

~~~bash
python examples/mock_api.py
~~~

The service binds to 127.0.0.1:8080.

| Route | Demonstration behavior |
|---|---|
| GET /api/private/profile | HTTP 200 for the fake demo bearer token; otherwise 401 |
| GET /api/admin/health | HTTP 403 |
| Other paths | HTTP 404 |

## 3. Set the fake token

PowerShell:

~~~powershell
$env:TEST_USER_A_TOKEN = "demo-user-token"
~~~

macOS/Linux:

~~~bash
export TEST_USER_A_TOKEN="demo-user-token"
~~~

## 4. Execute the YAML cases

Terminal 2:

~~~bash
authz-kit run examples/cases.yaml --base-url http://127.0.0.1:8080 --allow-host 127.0.0.1 --json-report authz-report.json
~~~

The expected checks are HTTP 200 for the demo profile and HTTP 403 for the admin-only route.

## 5. Review the output

The terminal prints PASS/FAIL per case. The JSON report contains total, passed, and failed counts plus the case ID, method, path, expected and actual status, and result message.

Exit codes:
- 0: every case matched.
- 1: one or more cases failed or lacked a credential.
- 2: invalid configuration, target, or invocation.

## 6. Adapt it to your own API

1. Create a YAML file for your own test cases.
2. Use test accounts you control and environment variables for their tokens.
3. Use the exact approved HTTPS hostname in both base URL and allow-list.
4. Start with low-impact read-only endpoints.
5. Verify expected status codes for each role.
6. Keep reports free of secrets and customer data.

The current implementation checks status codes only; it does not prove response content is correct or safe.

## Troubleshooting

**Missing environment variable:** The case role is an environment-variable name. Set it in the same shell where the CLI runs.

**Host is not allow-listed:** The hostname in base URL must exactly match one of the allow-host values. Do not include scheme or path in the allow-host argument.

**Plain HTTP rejected:** Plain HTTP is restricted to loopback addresses. Use HTTPS for any non-local environment.

**Method rejected:** Only GET, HEAD, and OPTIONS are supported.

**Redirect or TLS errors:** Redirects are not followed and TLS verification remains enabled. Fix the target or certificate; do not disable safeguards to force a passing run.
