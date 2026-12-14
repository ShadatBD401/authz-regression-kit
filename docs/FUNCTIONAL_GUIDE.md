# Functional Guide

This guide walks through the AuthZ Regression Kit workflow, from creating a test case to reviewing a report. Use a local mock or a staging API that you are explicitly authorized to test.

## 1. What the tool does

AuthZ Regression Kit replays predefined, read-only HTTP requests using credentials supplied through environment variables. It compares each response status with an expected status chosen by the test author.

Typical regression scenarios:
- A user can access their own permitted resource.
- A user cannot access another account's private resource.
- A non-administrator cannot access an administrator-only function.
- An administrator can access a resource explicitly allowed by policy.
- Selected response headers have expected values.

The tool does not determine whether a policy is correct. Your team must define expected behavior.

## 2. Install

Python 3.10+ is required.

```bash
git clone https://github.com/ShadatBD401/authz-regression-kit.git
cd authz-regression-kit
python -m venv .venv
```

Activate in PowerShell with `.venv\\Scripts\\Activate.ps1`, or on Linux/macOS with `source .venv/bin/activate`. Then:

```bash
python -m pip install -e ".[dev]"
```

## 3. Configure credentials safely

A case's `role` field is an environment-variable name, not a literal token.

```powershell
$env:TEST_USER_A_TOKEN = "synthetic-user-token"
$env:TEST_ADMIN_TOKEN = "synthetic-admin-token"
```

For CI, use encrypted secrets. Never commit a real token or paste it into an issue, pull request, screenshot, or report.

## 4. Write a simple case

```yaml
cases:
  - id: user-denied-admin-route
    method: GET
    path: /api/admin/health
    role: TEST_USER_A_TOKEN
    expected_status: 403
    description: Regular users are denied access to the admin-only route.
```

| Key | Required | Description |
|---|---:|---|
| `id` | Yes | Unique stable case identifier |
| `method` | Yes | GET, HEAD, or OPTIONS |
| `path` | Yes | Absolute path beginning with `/` |
| `role` | Yes | Environment-variable name containing the token |
| `expected_status` | Yes | Explicit expected HTTP status |
| `description` | No | Human-readable purpose |
| `expected_headers` | No | Exact response-header expectations |
| `role_matrix` | Alternative | Expand one scenario into identity-specific cases |

See [../examples/cases.yaml](../examples/cases.yaml).

## 5. Run the local demonstration

The sample API binds to `127.0.0.1:8080` and uses fake tokens. Start it:

```bash
python examples/mock_api.py
```

In another terminal:

```powershell
$env:TEST_USER_A_TOKEN = "demo-user-token"
authz-kit run examples/cases.yaml --base-url http://127.0.0.1:8080 --allow-host 127.0.0.1
```

The fixture is intentionally small and synthetic. It demonstrates the runner's request/response workflow; it is not a realistic production authorization system.

## 6. Test multiple identities

A role matrix expresses different expected results for one resource:

```yaml
cases:
  - id: profile-access
    method: GET
    path: /api/users/synthetic-user-b
    description: Compare access for two synthetic identities.
    role_matrix:
      - suffix: regular-user
        role: TEST_USER_A_TOKEN
        expected_status: 403
      - suffix: administrator
        role: TEST_ADMIN_TOKEN
        expected_status: 200
```

The matrix produces distinct checks using supplied suffixes. Expected statuses must come from the application's documented policy. The included mock API does not implement this profile route; point the example at a dedicated local fixture or your own authorized test API.

## 7. OpenAPI-assisted case generation

Add an `x-authz-regression` extension to an OpenAPI 3.0/3.1 operation:

```yaml
paths:
  /users/{userId}:
    get:
      x-authz-regression:
        checks:
          - id: user-a-cannot-read-user-b
            role: TEST_USER_A_TOKEN
            expected_status: 403
            path_params:
              userId: synthetic-user-b
```

Generate YAML:

```bash
authz-kit generate-openapi openapi.yaml --output generated-cases.yaml
```

Review the output before execution. The importer is offline and annotation-driven: it does not fetch remote API documents, enumerate a live service, or decide which status code is correct. See [../examples/openapi.yaml](../examples/openapi.yaml).

## 8. Assert response headers

```yaml
expected_headers:
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
```

Header names are case-insensitive. A mismatch fails the case. Reports expose mismatch names, not actual header values.

## 9. Generate reports

```bash
authz-kit run examples/cases.yaml \
  --base-url https://staging.example.test \
  --allow-host staging.example.test \
  --json-report results/authz-report.json \
  --html-report results/authz-report.html
```

Open the HTML file in a browser. Reports include case identifiers and outcome metadata, not response bodies or bearer tokens.

## 10. Exit codes

| Code | Meaning |
|---:|---|
| 0 | All checks matched expected outcomes |
| 1 | One or more checks failed or lacked a required credential |
| 2 | Invalid invocation or configuration |

## 11. Safety checklist

- Confirm written authorization and exact target scope.
- Prefer local/staging environments and synthetic accounts.
- Confirm expected status codes with the application owner.
- Use an exact `--allow-host` value.
- Keep credentials in environment variables or CI secrets.
- Do not add state-changing operations; the runner is intentionally read-only.
- Review reports before sharing; never attach secrets or customer information.

## 12. Troubleshooting

**Host is not allow-listed:** Ensure `--allow-host` exactly matches the base URL hostname.

**Credential missing:** Check that the environment variable named by `role` is set in the same shell or CI job.

**Unexpected status:** Confirm test identity, fixture state, endpoint, and expected policy. A mismatch is a regression signal, not proof by itself of a vulnerability.

**OpenAPI operation not imported:** Confirm the operation includes `x-authz-regression` and all required fields, including values for path parameters.
