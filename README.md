# AuthZ Regression Kit

A small, configuration-driven test runner for checking **known authorization expectations** in APIs you own or are explicitly authorized to test.

It is designed for repeatable regression testing in CI—not internet-wide scanning, exploitation, or proof of bounty eligibility.

## Why this exists

Authorization bugs often return a successful HTTP response when a caller should be denied. This kit lets a team encode expected outcomes for representative roles and resources, then rerun those checks after application changes.

## Features

- YAML test cases with explicit method, path, role, and expected status
- Credentials supplied through environment variables (never committed)
- Strict target allow-list to reduce accidental testing of the wrong host
- No crawling, fuzzing, payload generation, or destructive requests
- JSON report and non-zero exit code on failed expectations
- Local mock API example and pytest tests

## Quick start

Requires Python 3.10+.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -e ".[dev]"
```

Run the included local example:

```bash
python examples/mock_api.py
```

In another terminal:

```bash
python -m authz_kit run examples/cases.yaml \
  --base-url http://127.0.0.1:8080 \
  --allow-host 127.0.0.1
```

The sample uses deliberately fake tokens and a local-only mock server.

## Configuration

See [`examples/cases.yaml`](examples/cases.yaml). Each case includes:

- `id`: stable identifier
- `method`: GET, HEAD, or OPTIONS only by default
- `path`: path relative to the base URL
- `role`: name of an environment variable containing a bearer token
- `expected_status`: expected HTTP status
- `description`: human-readable intent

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

Set `TEST_USER_A_TOKEN` in your shell. Do not put real tokens in YAML, source code, issues, or screenshots.

## Safety model

- Only test systems you own or have written permission to assess.
- The runner requires an explicit `--allow-host` match.
- Only GET, HEAD, and OPTIONS are accepted unless the code is deliberately extended.
- Redirects are not followed.
- TLS verification remains enabled.
- The tool does not discover endpoints or create test data.
- Use synthetic accounts and non-production environments whenever possible.

## Exit codes

- `0`: all checks matched their expected status
- `1`: one or more checks did not match
- `2`: invalid configuration or invocation error

## Development

```bash
pip install -e ".[dev]"
pytest -q
ruff check .
```

## Roadmap

- [ ] OpenAPI operation-to-test-case generator (read-only)
- [ ] GitHub Actions example with secret-backed test credentials
- [ ] HTML report
- [ ] Optional response-header assertions
- [ ] Maintainer guide and contribution templates

## Contributing

Issues and pull requests are welcome. Please include a minimal reproducible example, avoid sharing secrets or customer data, and run tests before submitting.

## License

MIT. See [LICENSE](LICENSE).
