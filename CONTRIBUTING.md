# Contributing to AuthZ Regression Kit

Thank you for helping improve AuthZ Regression Kit. Contributions of code, tests, documentation, examples and careful bug reports are welcome.

## Good first contributions

- Add tests for malformed YAML and URL-validation edge cases.
- Improve CLI error messages without exposing secrets.
- Improve Windows, macOS and Linux setup instructions.
- Add safe documentation examples using synthetic accounts and local services.
- Improve JSON report structure while preserving backward compatibility.

## Before opening an issue

1. Search existing issues to avoid duplicates.
2. Describe the expected behavior and the behavior observed.
3. Include a minimal reproducible example.
4. Remove access tokens, cookies, personal data, customer information and private hostnames.

## Development setup

Use Python 3.10 or newer. Create a virtual environment and install the project in editable mode with development dependencies:

    python -m venv .venv
    python -m pip install -e ".[dev]"

Activate the virtual environment using the command appropriate for your shell. On Windows PowerShell, use `.venv\\Scripts\\Activate.ps1`; on macOS/Linux, use `source .venv/bin/activate`.

## Tests and style

Before submitting a pull request, run:

    pytest -q
    ruff check .

Add or update tests for behavior changes. Tests must use local fixtures, synthetic data or mocks; they must not send requests to third-party systems.

## Pull request checklist

- [ ] The change has a focused scope and a clear explanation.
- [ ] Tests cover the new or changed behavior.
- [ ] `pytest -q` passes.
- [ ] `ruff check .` passes.
- [ ] Documentation and examples are updated where necessary.
- [ ] No secrets, real user data or private endpoint details are included.
- [ ] No destructive HTTP methods or unsafe target-discovery behavior are introduced without prior maintainer discussion.

## Security-sensitive changes

Discuss significant changes to target validation, URL construction, credential handling, TLS, redirects, request methods or report output in an issue before implementing them. Preserve the project's conservative safety defaults.

## Pull request process

1. Fork the repository and create a descriptive branch.
2. Make a focused change and add tests.
3. Run the checks listed above.
4. Open a pull request against `main`, explain the motivation and summarize test results.
5. Respond constructively to review feedback.

By participating, you agree to follow the project Code of Conduct.
