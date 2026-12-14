# Functionality and Usage Guide

## 1. What this project does

AuthZ Regression Kit runs a fixed list of authorization checks that you define. For each case it reads a bearer token from an environment variable, sends a request to the configured base URL plus the case path, and compares the response status code with the expected status.

It is deliberately a small regression runner. It is not a scanner, crawler, fuzzer, exploit framework or complete authorization verification platform.

## 2. Execution flow

![Request and reporting flow](assets/request-flow.svg)

### Example terminal output

![Illustrative local demo output](assets/terminal-preview.svg)

## 3. Installation

Requirements: Python 3.10 or newer.

    python -m venv .venv
    # Windows PowerShell
    .venv\\Scripts\\Activate.ps1
    # macOS/Linux
    source .venv/bin/activate
    python -m pip install -e ".[dev]"

## 4. Run the local demonstration

Start the local API:

    python examples/mock_api.py

Set the fake demo token and run the cases in a second terminal:

    # PowerShell
    $env:TEST_USER_A_TOKEN = "demo-user-token"
    python -m authz_kit run examples/cases.yaml --base-url http://127.0.0.1:8080 --allow-host 127.0.0.1

    # Bash
    export TEST_USER_A_TOKEN=demo-user-token
    python -m authz_kit run examples/cases.yaml --base-url http://127.0.0.1:8080 --allow-host 127.0.0.1

The example server returns 200 for the demo user's own profile and 403 for the admin health route. It is bound to 127.0.0.1 and must not be exposed to a public network.

## 5. YAML case format

Each case requires:

| Field | Meaning |
| --- | --- |
| id | Unique, stable case identifier. |
| method | GET, HEAD or OPTIONS. |
| path | Absolute URL path beginning with one slash. |
| role | Environment variable name holding a bearer token. |
| expected_status | Integer HTTP status from 100 through 599. |
| description | Optional human-readable explanation. |

Example:

    cases:
      - id: user-cannot-read-admin-health
        method: GET
        path: /api/admin/health
        role: TEST_USER_A_TOKEN
        expected_status: 403
        description: A normal user must not access an admin-only endpoint.

## 6. CLI reference

    python -m authz_kit run CONFIG --base-url BASE_URL --allow-host HOST [--json-report PATH]

- CONFIG: YAML file containing a non-empty cases list.
- BASE_URL: absolute HTTP or HTTPS base URL.
- --allow-host: exact hostname allowed for the run; may be repeated.
- --json-report: output path; defaults to authz-report.json.

The installed console entry point is authz-kit, so the equivalent command is authz-kit run ...

## 7. Reports and exit codes

The terminal prints PASS or FAIL for each case and the expected and actual status. The JSON report contains total, passed, failed and per-case result data. It does not currently store response bodies or headers.

| Exit code | Meaning |
| --- | --- |
| 0 | Every configured check matched its expected status. |
| 1 | At least one check failed or a required environment variable was missing. |
| 2 | Invalid configuration, target or invocation error. |

## 8. Security and operational behavior

- Exact hostname allow-list is mandatory.
- Non-loopback targets must use HTTPS.
- TLS certificate verification is enabled.
- Redirect following is disabled.
- Request timeout is 10 seconds, with a 5-second connect timeout.
- Only GET, HEAD and OPTIONS are accepted by the current validator.
- Missing credentials fail the corresponding case without sending a request.
- HTTP errors are summarized by exception type; response bodies are not included in the report.

## 9. Current limitations

- Checks status codes only; no response-body, JSON-field, header or timing assertions.
- No role matrix generator, endpoint discovery, OpenAPI import or automatic test generation.
- No built-in concurrency, retry policy or rate controller.
- No HTML report yet.
- The included mock server is a demonstration fixture, not a production server.
- A status code alone may not establish whether access control is correct; validate the application behavior and data exposure independently.

## 10. Troubleshooting

**Missing environment variable:** set the exact variable named in the case role field in the same terminal session.

**Host is not allow-listed:** pass the exact hostname with --allow-host. Do not add a URL or path where a hostname is expected.

**Plain HTTP rejected:** use HTTPS for remote systems. HTTP is allowed only for local loopback addresses.

**Unexpected status:** verify the test account, token permissions, endpoint path and expected policy. Do not change the expected status merely to make a test pass.

## 11. Safe roadmap

Potential future work, subject to tests and review:

- Response-header and JSON-path assertions
- HTML report output with safe escaping
- OpenAPI-assisted generation of read-only test skeletons
- CI examples using repository secrets
- Better per-case timeout and connection diagnostics

These are proposed improvements, not currently implemented features.