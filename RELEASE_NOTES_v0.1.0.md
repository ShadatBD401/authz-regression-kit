# AuthZ Regression Kit v0.1.0 — Release notes draft

> Draft release notes. This file is not a published GitHub Release.

## Overview

The first version provides a small, configuration-driven runner for repeatable authorization status-code checks against APIs that the operator owns or is explicitly authorized to test.

## Included

- YAML-defined authorization test cases.
- Bearer credentials loaded from environment variables.
- Exact hostname allow-list validation.
- HTTPS enforcement for non-loopback targets.
- GET, HEAD and OPTIONS methods only.
- Redirects disabled and TLS verification enabled.
- Terminal PASS/FAIL output, JSON report and process exit codes.
- Local mock API, sample cases and pytest tests.

## Requirements

- Python 3.10 or newer.

## Install from source

    python -m pip install .

## Run the local example

    python examples/mock_api.py

In another terminal, set `TEST_USER_A_TOKEN` to the local demo value `demo-user-token`, then run:

    python -m authz_kit run examples/cases.yaml --base-url http://127.0.0.1:8080 --allow-host 127.0.0.1

## Limitations

This version compares HTTP status codes only. It does not crawl, fuzz, discover endpoints, follow redirects, or send mutating HTTP methods. Use only against systems you own or are authorized to test.

## Before publishing

The maintainer should verify the final tag and commit, run the test suite, review the package metadata, choose a distribution channel, and attach the source archive or wheel if publishing a GitHub Release or package.
