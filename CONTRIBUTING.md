# Contributing

Thank you for considering a contribution to AuthZ Regression Kit. Focused bug fixes, tests, documentation, examples, and carefully scoped features are welcome.

## Before you start

1. Search existing issues and pull requests to avoid duplicate work.
2. For substantial changes, open an issue first and describe the use case.
3. Never include real credentials, customer data, private URLs, or sensitive API responses.
4. Keep automated tests local and synthetic. Do not probe third-party services.
5. Do not weaken the host allow-list, TLS verification, redirect restriction, or read-only method policy without a documented security design review.

## Development setup

Python 3.10+:

```bash
git clone https://github.com/ShadatBD401/authz-regression-kit.git
cd authz-regression-kit
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\Activate.ps1
python -m pip install -e ".[dev]"
```

## Checks before opening a PR

```bash
pytest -q
ruff check .
```

For configuration parsing changes, add valid and invalid test cases. For reporting changes, verify escaping and ensure secrets/response bodies are not disclosed. For network behavior, use a local mock server.

## Pull request checklist

- [ ] Clear problem statement and bounded scope.
- [ ] Tests cover new behavior and relevant negative cases.
- [ ] Documentation and examples are updated.
- [ ] No credentials, personal data, or private target details are included.
- [ ] `pytest -q` passes.
- [ ] `ruff check .` passes.
- [ ] Security implications and compatibility changes are explained.

## Good first contributions

- Add synthetic examples for common object-level authorization policies.
- Improve OpenAPI annotation documentation.
- Add tests for malformed or ambiguous configuration.
- Improve HTML report accessibility.
- Improve Windows and CI usage documentation.
- Review documentation for clarity and correctness.

## Community expectations

Be respectful, constructive, and collaborative. Harassment, discrimination, threats, and publishing private information are not acceptable. Maintainers may close contributions that violate this standard.
