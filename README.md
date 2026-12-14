# AuthZ Regression Kit

A configuration-driven regression test runner for verifying **known API authorization expectations** against systems you own or are explicitly authorized to test.

It is intended for repeatable checks in development and CI—not internet-wide scanning, endpoint discovery, exploitation, or proof of bounty eligibility.

## Why this exists

Authorization defects such as broken object-level authorization (BOLA/IDOR) and broken function-level authorization can reappear when application code changes. This project lets a team encode expected outcomes for representative test identities and rerun those checks as part of its release process.

## Current capabilities

- YAML-defined checks with explicit method, path, role, and expected HTTP status.
- Credentials loaded from environment variables; no credentials stored in case files.
- Exact hostname allow-list with HTTPS required for non-loopback targets.
- Only GET, HEAD, and OPTIONS requests are accepted by default.
- Redirects are not followed and TLS certificate verification stays enabled.
- JSON and optional standalone HTML reports; report fields are HTML-escaped.
- Optional exact response-header assertions (mismatch names only in reports).
- Non-zero process exit when expectations fail.
- Local synthetic API example and automated tests.
- GitHub Actions workflow for tests and linting across Python versions.

## Requirements and installation

Python 3.10 or newer is required.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

python -m pip install -e ".[dev]"
```

## Run the local demonstration

Start the mock API in one terminal:

```bash
python examples/mock_api.py
```

In a second terminal, set the synthetic token and run the checks:

```bash
# Windows PowerShell
$env:TEST_USER_A_TOKEN = "demo-user-token"

# macOS/Linux
export TEST_USER_A_TOKEN="demo-user-token"

python -m authz_kit run examples/cases.yaml \\
  --base-url http://127.0.0.1:8080 \\
  --allow-host 127.0.0.1
```

The sample server binds only to loopback and uses a deliberately fake token.

## Generate cases from OpenAPI

The importer reads OpenAPI 3.0.x and 3.1.x YAML or JSON files. A complete synthetic example is available in [examples/openapi.yaml](examples/openapi.yaml). It does not make network requests, resolve remote references, infer authorization policy, or guess expected status codes. Only operations explicitly annotated with `x-authz-regression` are converted.

Example annotation:

```yaml
paths:
  /users/{userId}:
    get:
      summary: Read a user
      x-authz-regression:
        checks:
          - id: user-cannot-read-other-profile
            role: TEST_USER_A_TOKEN
            expected_status: 403
            path_params:
              userId: synthetic-other-user
```

Every generated check must explicitly provide its ID, credential environment-variable name, and expected status. Every OpenAPI path parameter must have an explicit synthetic `path_params` value. Values are URL-encoded before being written to the generated configuration.

Generate a case file:

```bash
authz-kit generate-openapi openapi.yaml --output examples/cases.generated.yaml
```

Review the generated YAML before running it. The importer accepts only GET, HEAD, and OPTIONS annotations; annotating a state-changing method is an error.

## Case configuration

See [examples/cases.yaml](examples/cases.yaml). Each case has:

| Field | Meaning |
|---|---|
| `id` | Unique, stable identifier (letters, digits, dot, underscore, hyphen). |
| `method` | `GET`, `HEAD`, or `OPTIONS`. |
| `path` | Absolute URL path beginning with `/`; query strings are not configured here. |
| `role` | Name of an environment variable containing a bearer token. |
| `expected_status` | Expected HTTP status code from 100 to 599. |
| `description` | Optional human-readable purpose of the check. |

Example:

```yaml
cases:
  - id: user-cannot-read-another-users-profile
    method: GET
    path: /api/users/other-user
    role: TEST_USER_A_TOKEN
    expected_status: 403
    description: A regular user must not read another user's private profile.
```

The `role` field is an environment-variable name, not a role label. Set the variable in the process environment. Never put real tokens in YAML, source code, issues, logs, or screenshots.

## Role-matrix and cross-account checks

A single request path can be tested with multiple synthetic identities and different expected outcomes:

```yaml
cases:
  - id: cross-account-profile
    method: GET
    path: /api/users/synthetic-user-b
    description: User A must not read User B's profile; an administrator may.
    role_matrix:
      - suffix: user-a
        role: TEST_USER_A_TOKEN
        expected_status: 403
      - suffix: administrator
        role: TEST_ADMIN_TOKEN
        expected_status: 200
```

The runner expands this into separately identified checks before making any requests. Each matrix entry must provide a unique safe `suffix`, an environment-variable `role`, and an explicit `expected_status`. This does not guess authorization policy: the maintainer must define the expected result for each test identity. See [examples/role-matrix.yaml](examples/role-matrix.yaml). With the local mock API running, set `TEST_USER_A_TOKEN=demo-user-token` and `TEST_ADMIN_TOKEN=demo-admin-token`, then run `python -m authz_kit run examples/role-matrix.yaml --base-url http://127.0.0.1:8080 --allow-host 127.0.0.1`.

## Safety boundaries

- Only test systems for which you have explicit authorization.
- The runner requires an exact hostname allow-list match.
- HTTPS is required except for loopback addresses used by local demos.
- Only GET, HEAD, and OPTIONS are enabled by default; no state-changing methods.
- Redirects are disabled to avoid silently sending credentials to another host.
- TLS verification is enabled.
- The runner does not crawl, discover endpoints, fuzz, or create test data.
- Prefer synthetic accounts and non-production environments.

These controls reduce accidental risk; they do not replace authorization, test planning, or review of the target environment.

## Reports and exit codes

The default output is `authz-report.json`; override it with `--json-report`. Add `--html-report authz-report.html` to write a standalone HTML report. Dynamic values are HTML-escaped; reports do not include response bodies or bearer tokens.

Cases may optionally assert response headers:

```yaml
expected_headers:
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
```

Header names are case-insensitive. A mismatch fails the case, and the report lists only the mismatched header names—not their values.

- `0`: every check matched its expected status.
- `1`: at least one check failed or lacked a required credential.
- `2`: invalid invocation or configuration.

Reports contain case metadata and status outcomes, not response bodies or bearer tokens.

## Development

```bash
python -m pip install -e ".[dev]"
pytest -q
ruff check .
```

Pull requests run the same tests and lint checks through GitHub Actions. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## Roadmap

- [x] Read-only OpenAPI 3.x operation importer with explicit expected-status annotations.
- [ ] Role and cross-account scenario templates.
- [x] Optional response-header assertions.
- [x] Standalone HTML report output.
- [ ] Release automation and package publishing.

## Contributing

Issues and pull requests are welcome. Include a minimal reproducible example, do not share secrets or customer data, and add tests for behavioral changes.

## License

MIT. See [LICENSE](LICENSE).
