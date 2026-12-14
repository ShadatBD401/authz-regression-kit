# AuthZ Regression Kit

**Repeatable authorization checks for APIs you own or are explicitly authorized to test.**

AuthZ Regression Kit is a small Python command-line tool for expressing authorization expectations as YAML cases and checking them against an API. It is intended for regression testing during development and CI—not internet-wide scanning or exploitation.

## Project at a glance

- Python 3.10+
- YAML-driven test cases
- Bearer tokens read from environment variables
- Exact hostname allow-list
- Read-only HTTP methods: GET, HEAD and OPTIONS
- Redirects disabled and TLS certificate verification enabled
- JSON result report and CI-friendly exit codes

## How it works

![AuthZ Regression Kit architecture](docs/assets/architecture.svg)

### Example terminal view

![Illustrative CLI output](docs/assets/terminal-preview.svg)

1. Define an expected authorization outcome in examples/cases.yaml.
2. Start a local mock API or point the runner at an explicitly authorized test API.
3. Provide test credentials through environment variables.
4. Run the cases. Each actual HTTP status is compared with its expected status.
5. Review the terminal summary and generated JSON report.

## Quick start

Install Python 3.10 or newer, then from the repository root create a virtual environment and install the project with its development dependencies:

    python -m venv .venv
    # Windows PowerShell: .venv\\Scripts\\Activate.ps1
    # macOS/Linux: source .venv/bin/activate
    python -m pip install -e ".[dev]"

Start the local demonstration API in terminal 1:

    python examples/mock_api.py

In terminal 2, set the demonstration credential and run the test cases:

    # Windows PowerShell
    $env:TEST_USER_A_TOKEN = "demo-user-token"
    python -m authz_kit run examples/cases.yaml --base-url http://127.0.0.1:8080 --allow-host 127.0.0.1

    # macOS/Linux
    export TEST_USER_A_TOKEN=demo-user-token
    python -m authz_kit run examples/cases.yaml --base-url http://127.0.0.1:8080 --allow-host 127.0.0.1

The local mock server binds to loopback only and uses synthetic responses and a fake token. Do not reuse this token anywhere else.

## Example case

    cases:
      - id: user-cannot-read-admin-health
        method: GET
        path: /api/admin/health
        role: TEST_USER_A_TOKEN
        expected_status: 403
        description: A normal user must not access an admin-only endpoint.

The role field names the environment variable that contains the bearer token; it is not the token itself. See examples/cases.yaml for the complete sample.

## Functionality guide

| Component | Purpose |
| --- | --- |
| YAML case loader | Validates required fields, unique case IDs, methods, paths and expected HTTP status codes. |
| Target guard | Requires an explicit exact-host allow-list; remote targets require HTTPS. |
| HTTP runner | Sends one request per case with a bearer token, a 10-second timeout and redirects disabled. |
| Result comparison | Compares the returned status code with the expected status. |
| JSON report | Writes a summary and per-case results to authz-report.json by default. |
| CLI exit status | Returns 0 for all passing cases, 1 for failed expectations and 2 for configuration/invocation errors. |

See docs/FUNCTIONALITY.md for detailed usage, examples, limitations and troubleshooting.

## Safety boundaries

- Only assess systems you own or have explicit written permission to test.
- Use synthetic accounts and staging systems where possible.
- The runner currently allows GET, HEAD and OPTIONS only.
- It does not follow redirects, crawl endpoints, fuzz inputs or use mutating HTTP methods; it does not intentionally create test records.
- TLS verification is enabled. Plain HTTP is accepted only for localhost/loopback.
- Keep credentials in environment variables or a secrets manager. Never commit tokens or paste them into issues.
- A passing status-code check is evidence of that one expectation only; it is not proof that an entire application is secure.

## Development

    python -m pip install -e ".[dev]"
    pytest -q
    ruff check .

## Contributing

Bug reports, documentation improvements and focused pull requests are welcome. Read CONTRIBUTING.md before opening a PR. Good first contributions include tests for validation edge cases, clearer error messages, documentation and safe report improvements.

## Project links

- [Functionality guide](docs/FUNCTIONALITY.md)
- [Contribution guide](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)
- [Security policy](SECURITY.md)
- [v0.1.0 release notes draft](RELEASE_NOTES_v0.1.0.md)
- [Example cases](examples/cases.yaml)
- [Open issues](https://github.com/ShadatBD401/authz-regression-kit/issues)
- [Releases](https://github.com/ShadatBD401/authz-regression-kit/releases)
- [Packages](https://github.com/ShadatBD401/authz-regression-kit/packages)

## Maintainer and community

Created and maintained by [ShadatBD401](https://github.com/ShadatBD401). Contributions are welcome; see the contributor guide to get started.

## License

MIT. See LICENSE.

---

## Visual walkthrough

These are documentation illustrations, not screenshots of a live application.

![Execution flow](docs/images/execution-flow.svg)

![Illustrative terminal report](docs/images/terminal-report.svg)

## Releases, packages, and contributors

- **Releases:** [View release history](https://github.com/ShadatBD401/authz-regression-kit/releases). The version in CHANGELOG.md does not itself mean a GitHub Release has been published.
- **Packages:** [View repository packages](https://github.com/users/ShadatBD401/packages?repo_name=authz-regression-kit). Package publication is not claimed until a real package is built and published.
- **Contributors:** [View the contributor graph](https://github.com/ShadatBD401/authz-regression-kit/graphs/contributors). GitHub attributes contributors based on commit history; do not add placeholder names.
- **Inviting developers:** Maintainers can invite confirmed collaborators from Settings → Collaborators and teams. Invite only people whose GitHub usernames are known and who have agreed to participate.

Suggested repository description: “A safe, YAML-driven Python CLI for repeatable API authorization regression checks with explicit host allow-listing and JSON reports.”

Suggested topics: authorization, access-control, security-testing, regression-testing, api-security, python, pytest, devsecops.
