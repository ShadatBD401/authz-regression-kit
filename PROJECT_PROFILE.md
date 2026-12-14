# Repository Profile and Community Guide

> This document describes the **v0.3.0 development branch** of AuthZ Regression Kit. It is not a claim that v0.3.0 has been released or published. Check the default branch and the Releases page before using any feature described here.

## 1. Project identity

**Repository:** [ShadatBD401/authz-regression-kit](https://github.com/ShadatBD401/authz-regression-kit)  
**Project name:** AuthZ Regression Kit  
**Package name:** `authz-regression-kit`  
**CLI command:** `authz-kit`  
**Language:** Python 3.10+  
**License:** MIT  
**Category:** API security engineering · authorization regression testing

### Recommended GitHub About description

Use this concise description in the repository's **About → Description** field:

> A safe, YAML-driven Python toolkit for repeatable API authorization regression checks, role-matrix testing, OpenAPI-assisted case generation, and JSON/HTML reporting.

### Website field

There is no dedicated project website verified in this repository yet. Recommended options:

1. Enable GitHub Pages and publish the project documentation, then use the resulting Pages URL here; or
2. Leave the Website field blank until a project documentation site exists.

Do not use a personal portfolio URL as the project website unless you intentionally want visitors to leave the project documentation.

### Recommended repository topics

Add these GitHub topics (GitHub allows up to 20):

`authorization` · `access-control` · `api-security` · `security-testing` · `regression-testing` · `api-testing` · `python` · `openapi` · `owasp` · `appsec` · `devsecops` · `security-automation` · `broken-access-control`

## 2. What the project does

AuthZ Regression Kit makes authorization expectations repeatable. A maintainer defines which synthetic identity should receive which HTTP outcome for a specific API operation. The tool runs those declared checks against an explicitly allow-listed API and reports mismatches.

### Development-branch capabilities

- YAML-defined authorization test cases.
- Credentials loaded from environment variables rather than stored in test files.
- Role-matrix expansion for explicit cross-account scenarios.
- Offline OpenAPI 3.0/3.1 case generation from operations annotated with `x-authz-regression`.
- Optional response-header assertions.
- JSON and standalone HTML reports.
- Exact hostname allow-listing; HTTPS required for non-loopback targets.
- GET, HEAD, and OPTIONS only; redirects disabled; TLS verification enabled.
- CI test matrix, Ruff linting, pip-audit, and Dependabot configuration.

**Important:** The tool does not infer the correct authorization policy. The expected status and identity permissions must be defined by the application owner. It is a regression runner—not a crawler, fuzzer, internet-wide scanner, or exploit framework.

## 3. Visual overview

The workflow and report references are translated into repository-hosted illustrations. The report dashboard is generated from real CLI results; the workflow view documents the CLI pipeline rather than claiming a shipped graphical editor. See [Workflow and Report Dashboard](docs/WORKFLOW_AND_REPORTS.md).

### Architecture

![AuthZ Regression Kit architecture](docs/images/architecture.svg)

### Authorization workflow

![Authorization workflow illustration](docs/images/workflow-editor.svg)

The workflow graphic documents the CLI execution stages and safety gates. It is an illustration, not a screenshot or a claim that a graphical node editor is shipped.

### HTML test report dashboard

![Interactive HTML report dashboard preview](docs/images/report-dashboard-preview.svg)

The dashboard illustration shows the layout of the generated standalone HTML report. Actual report values come from CLI test results; the preview itself uses fictional example values. See [Workflow and Report Dashboard](docs/WORKFLOW_AND_REPORTS.md) for the report behavior and limitations.

### Main execution sequence

1. Define YAML cases or annotate selected OpenAPI operations.
2. Load synthetic credentials from environment variables or CI secrets.
3. Validate the configuration and exact destination hostname.
4. Send the restricted read-only requests.
5. Compare actual status/header results with maintainer-defined expectations.
6. Write JSON and optional HTML reports; return a CI-friendly exit code.

## 4. Quick functionality guide

### Install from a source checkout

```bash
git clone https://github.com/ShadatBD401/authz-regression-kit.git
cd authz-regression-kit
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install the development version:

```bash
python -m pip install -e ".[dev]"
```

### Define a simple test

```yaml
cases:
  - id: regular-user-denied-admin-route
    method: GET
    path: /api/admin/health
    role: TEST_USER_A_TOKEN
    expected_status: 403
    description: A regular user must not access an administrator-only route.
```

The `role` value is the name of an environment variable, not the bearer token itself.

### Run a check

```powershell
$env:TEST_USER_A_TOKEN = "your-synthetic-test-token"

authz-kit run cases.yaml `
  --base-url https://staging.example.test `
  --allow-host staging.example.test `
  --json-report authz-report.json `
  --html-report authz-report.html
```

Use only an environment you own or have explicit written permission to test. Use synthetic accounts and staging systems whenever possible.

### Generate cases from annotated OpenAPI

```bash
authz-kit generate-openapi openapi.yaml --output generated-cases.yaml
```

Only operations explicitly annotated with `x-authz-regression` are imported. Review generated cases and expected outcomes before running them. The importer does not fetch remote references or infer policy.

### Exit codes

| Code | Meaning |
|---:|---|
| `0` | Every configured check matched its expected outcome |
| `1` | At least one check failed or a required credential was missing |
| `2` | Invalid invocation or configuration |

For full command details, YAML fields, examples, security behavior, and troubleshooting, read [the Functional Guide](docs/FUNCTIONAL_GUIDE.md) and [Architecture and Design](docs/ARCHITECTURE.md).

## 5. Releases and versioning

### Verified repository status at the time this profile was prepared

- The default branch is `main`.
- The default branch's `pyproject.toml` reports version `0.1.0`.
- The GitHub Releases API returned an empty release list during the repository check.
- The `feature/v0.3.0-html-reporting-security` branch contains the newer v0.3.0 development work, but it is not the default branch.

A version in `pyproject.toml` or a pushed branch is **not the same thing as a published GitHub Release**. Before publishing v0.3.0, review and merge the development branch, run the full CI workflow on the intended release commit, verify the changelog and package metadata, create a version tag, and publish release notes that match the actual code.

### Suggested release-note structure

- Summary of the release and intended audience.
- Added capabilities, each linked to the relevant documentation.
- Security restrictions and compatibility notes.
- Installation instructions.
- Test/CI evidence linked to the exact commit or workflow run.
- Known limitations and upgrade notes.

Do not describe a development branch as a stable release or claim a test result unless the linked workflow run proves it for the released commit.

## 6. Python package publishing

The Python distribution name is `authz-regression-kit`; the command-line entry point is `authz-kit`.

Before publishing to PyPI or GitHub Packages:

1. Confirm the intended version in `pyproject.toml`.
2. Build source and wheel distributions from the reviewed release commit.
3. Inspect the generated artifacts and confirm package contents exclude caches, credentials, local reports, and test secrets.
4. Run tests, linting, and dependency auditing.
5. Publish through a trusted publisher or a narrowly scoped publishing token.
6. Verify the package page, install command, metadata, and release checksum after publication.

Example local build workflow (requires the `build` package):

```bash
python -m pip install build
python -m build
```

No package publication is claimed by this document. Add the final registry URL here only after the package is actually published and verified.

## 7. Contributors and collaboration

Contributions are welcome from Python developers, application-security engineers, API developers, QA engineers, and technical writers.

### Suggested contributor roles

| Role | Helpful contribution |
|---|---|
| Python maintainer | Validation, CLI quality, compatibility, packaging |
| API security contributor | Synthetic object/function-level authorization examples |
| OpenAPI contributor | Importer edge cases and annotation documentation |
| QA/test contributor | Negative tests, fixtures, cross-version test coverage |
| Documentation contributor | Tutorials, diagrams, accessibility, Windows setup |
| CI/supply-chain contributor | Workflow hardening, dependency updates, release automation |

### Invite collaborators

GitHub collaborator invitations require the exact GitHub usernames and an owner-authorized action. No usernames were supplied with this request, so no invitations have been sent.

To invite a person manually:

1. Open the repository **Settings**.
2. Open **Collaborators** (or **Collaborators and teams**).
3. Select **Add people**.
4. Enter the person's exact GitHub username.
5. Choose the least privilege needed—normally **Write** for an active code contributor; use **Maintain** only for a trusted maintainer.
6. Send the invitation and wait for the person to accept it.

Do not grant Admin access to ordinary contributors. For occasional external contributions, a fork-and-pull-request workflow is sufficient; direct collaborator access is not required.

### First contributions to offer

- Add synthetic fixtures for object-level and function-level access-control cases.
- Add tests for malformed YAML and OpenAPI annotations.
- Improve report accessibility and mobile layout.
- Add Windows PowerShell examples and troubleshooting.
- Improve packaging and release automation without weakening the safety controls.

Read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting changes.

## 8. Repository completion checklist

- [ ] Set the About description using the suggested text above.
- [ ] Add the recommended repository topics.
- [ ] Add a project documentation website after GitHub Pages or another documentation host is configured.
- [ ] Review and merge the v0.3.0 development branch before describing those capabilities as part of `main`.
- [ ] Publish a GitHub Release only from a reviewed, tested tag.
- [ ] Publish the Python package only after validating the built artifacts.
- [ ] Add verified release and package links to the README.
- [ ] Invite named collaborators with least-privilege permissions.
- [ ] Confirm branch rules, required CI checks, Dependabot, secret scanning, and private vulnerability reporting in repository settings.

## 9. Project links

- [Source repository](https://github.com/ShadatBD401/authz-regression-kit)
- [Issues](https://github.com/ShadatBD401/authz-regression-kit/issues)
- [Pull requests](https://github.com/ShadatBD401/authz-regression-kit/pulls)
- [Releases](https://github.com/ShadatBD401/authz-regression-kit/releases)
- [Packages](https://github.com/users/ShadatBD401/packages?repo_name=authz-regression-kit)
- [Functional Guide](docs/FUNCTIONAL_GUIDE.md)
- [Architecture and Design](docs/ARCHITECTURE.md)
- [Security Policy](SECURITY.md)
- [Contributing Guide](CONTRIBUTING.md)

---

**Maintainer:** [ShadatBD401](https://github.com/ShadatBD401)  
**License:** MIT  
**Status:** v0.3.0 development branch; release and package publication must be verified separately.
