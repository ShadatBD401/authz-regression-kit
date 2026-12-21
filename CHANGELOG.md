# Changelog

All notable project changes are documented here.

## Unreleased
\n- Added a dedicated installation and quick-start guide.\n- Added structured bug-report and feature-request templates to make external contributions easier to triage.\n- Added a manual workflow that runs the local synthetic API, generates actual HTML/JSON reports, and captures a browser screenshot artifact.\n- Added a PyPI Trusted Publishing workflow that builds and validates distributions on version tags. PyPI publication requires the repository owner to configure the matching trusted publisher; no package or release is claimed by this change.\n\n
- Added a dedicated installation and quick-start guide.
- Added structured bug-report and feature-request templates to make external contributions easier to triage.
- Added a manual workflow that runs the local synthetic API, generates a real HTML/JSON report, and captures a browser screenshot artifact.
- Added a PyPI Trusted Publishing workflow that builds and validates distributions on version tags. PyPI publication requires the repository owner to configure the matching trusted publisher; no package or release is claimed by this change.

## Unreleased

### v0.3.0 development candidate
- Added optional standalone HTML reports with HTML escaping and response-header assertions.
- Added YAML role-matrix expansion for explicit cross-account tests using synthetic identities.
- Added dependency audit automation and Dependabot update configuration.
- Added a repository-scoped security review document with explicit scope and limitations.


### v0.2.0 development candidate
- Hardened configuration and target validation, added an explicitly annotated OpenAPI importer, and added a Python 3.10–3.13 CI matrix.
- Expanded the automated suite to cover local HTTP execution and OpenAPI conversion.

### Added
- Expanded validation tests for configuration, host allow-listing, and local HTTP execution.
- GitHub Actions CI across supported Python versions.
- Security reporting and safe-use policy.

### Changed
- Hardened YAML case validation, environment-variable name validation, URL path checks, and hostname normalization.
- YAML parsing and file-read failures are now reported as configuration errors rather than uncaught parser exceptions.
