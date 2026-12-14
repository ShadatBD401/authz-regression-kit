# Changelog

All notable project changes are documented here.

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
