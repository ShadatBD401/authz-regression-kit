# Repository Security Review — AuthZ Regression Kit

**Review date:** 2026-12-14  
**Repository:** https://github.com/ShadatBD401/authz-regression-kit  
**Reviewed development baseline:** `feature/v0.3.0-html-reporting-security`  
**Review type:** Source-code and repository-configuration review; not a third-party penetration test.

## Executive summary

The reviewed application code did not reveal a confirmed critical or high-severity vulnerability during this limited review. The tool has meaningful safety controls: exact hostname allow-listing, HTTPS for non-loopback destinations, a restricted HTTP method set, disabled redirect following, TLS verification, environment-based credentials, and reports that omit response bodies and bearer tokens.

This conclusion is limited to the reviewed commit and files. It is not a guarantee that the project is vulnerability-free, and it is not an assessment of GitHub.com, GitHub's production infrastructure, or other GitHub users' repositories.

## Scope

Reviewed:
- YAML case parsing and validation in `authz_kit/runner.py`;
- OpenAPI import and generated-case validation in `authz_kit/openapi.py`;
- CLI argument handling and report generation;
- local demonstration server and sample configurations;
- GitHub Actions CI workflow and repository dependency configuration;
- automated tests for validation, local HTTP execution, OpenAPI import, role-matrix expansion, report escaping, and response-header checks.

Not reviewed or not verifiable through the connected integration:
- GitHub.com production services, GitHub Actions platform internals, or GitHub account infrastructure;
- private organization settings or other repositories;
- branch-protection configuration (the API returned 403 for the protection endpoint);
- secret-scanning and code-scanning alert state (the connected integration did not provide access to those endpoints);
- live deployments or third-party APIs;
- a full dependency/SBOM analysis of every possible installation environment.

## Findings

### R-04 — Vulnerable pytest version in the development dependency range\n\n**Severity:** Medium (CVSS 3.1: 6.8; local attack vector)  \n**Affected component:** pytest development/test dependency; not a runtime dependency of the installed AuthZ Regression Kit.  \n**Evidence:** The first CI dependency audit installed pytest 8.4.2 due to the project's `pytest>=8,<9` development constraint. `pip-audit` reported `PYSEC-2026-1845` / `GHSA-6w46-j5rx-g56g` (alias `CVE-2025-71176`). The advisory states that pytest versions through 9.0.2 on Unix use predictable `/tmp/pytest-of-{user}` directory naming, potentially allowing local denial of service or privilege escalation. The fix is pytest 9.0.3. [OSV advisory](https://osv.dev/vulnerability/PYSEC-2026-1845).  \n**Impact:** Developers or CI runners using the vulnerable pytest version may be exposed to a local filesystem attack when running tests on affected Unix systems. This is not an unauthenticated remote vulnerability in the toolkit.  \n**Remediation:** Require pytest 9.0.3 or later and rerun dependency audit and tests.  \n**Status:** Fixed. The development dependency floor is now pytest 9.0.3, and the successful CI audit reported no known vulnerabilities.\n\n### No confirmed critical/high-severity issue identified in reviewed source

No reproducible critical or high-severity exploit was established in the reviewed source files. Do not interpret this as a clean security certification.

### R-01 — Dependency update automation was absent on the reviewed baseline

**Severity:** Low (maintenance / supply-chain exposure)  
**Evidence:** No `.github/dependabot.yml` was present on the reviewed baseline.  
**Impact:** Vulnerable dependency ranges may remain unnoticed until a maintainer manually checks upstream advisories.  
**Remediation:** Add weekly Dependabot updates for Python dependencies and GitHub Actions. Run an automated dependency audit in CI.  
**Status:** Addressed in this development branch by adding weekly Dependabot configuration and a `pip-audit` CI step. The successful post-fix audit reported no known vulnerabilities.

### R-02 — GitHub Actions are referenced by mutable version tags

**Severity:** Low (CI supply-chain hardening)  
**Evidence:** The workflow references `actions/setup-python@v5`, a version tag rather than a full commit SHA.  
**Impact:** A mutable action tag is a weaker integrity boundary than a commit-SHA pin.  
**Remediation:** Pin third-party actions to reviewed full commit SHAs and let Dependabot propose controlled updates.  
**Status:** Addressed in this branch by pinning `actions/setup-python` to the reviewed v6.2.0 commit SHA; Dependabot is configured to propose future action updates.

### R-03 — Repository security controls could not be fully verified

**Severity:** Informational / verification gap  
**Evidence:** The connected GitHub integration returned 403 for branch-protection inspection and did not permit verification of secret-scanning and code-scanning alert state.  
**Impact:** This review cannot establish whether the default branch requires reviews, enforces status checks, or has all GitHub security features enabled.  
**Remediation:** The repository owner should verify branch protection/rulesets, secret scanning, push protection, Dependabot alerts, and private vulnerability reporting in GitHub repository settings. Require CI checks before merging.  
**Status:** Unverified; no claim is made that these controls are disabled.

## Security controls observed in source

- Only `GET`, `HEAD`, and `OPTIONS` are accepted by the runner.
- Exact hostname allow-list matching is required.
- Plain HTTP is restricted to loopback addresses.
- Redirect following is disabled.
- TLS certificate verification is enabled.
- Credentials are read from environment variables, not YAML test cases.
- YAML and OpenAPI inputs are validated before request execution.
- HTML report values are escaped before insertion into the document.
- Reports contain status outcomes and case metadata, not response bodies or bearer tokens.
- CI declares read-only repository contents permission.

These controls reduce risk but do not replace authorization, safe test planning, or target-specific review.

## Verification plan

Before publishing a stable release:
1. Complete CI on Python 3.10–3.13, including the dependency audit.
2. Review and pin GitHub Actions to immutable commit SHAs.
3. Enable and verify branch protection or rulesets for `main`.
4. Verify Dependabot alerts, secret scanning, push protection, and private vulnerability reporting where available.
5. Test the CLI against only the included local synthetic API and synthetic credentials.
6. Publish a tagged release only after maintainer review and successful checks.

## Responsible disclosure boundary

This report concerns only the named open-source repository and its reviewed source/configuration. It does not allege a vulnerability in GitHub itself. Any security testing of GitHub-owned production assets must follow the exact scope and rules of an applicable official program, with non-destructive proof and no access to other users' data.

## Reproduction and evidence

The automated regression suite is the reproducible evidence for the code-level behavior described above. CI results should be linked here after the v0.3.0 development workflow completes. No live production target was tested as part of this review.
