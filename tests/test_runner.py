from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pytest

from authz_kit.runner import _validate_target, load_cases, run_cases


def write_config(tmp_path, case_text):
    path = tmp_path / "cases.yaml"
    path.write_text(case_text, encoding="utf-8")
    return path


def test_rejects_non_allowlisted_host():
    with pytest.raises(ValueError, match="not allow-listed"):
        _validate_target("https://example.com", {"localhost"})


def test_rejects_plain_http_remote_host():
    with pytest.raises(ValueError, match="Plain HTTP"):
        _validate_target("http://example.com", {"example.com"})


def test_accepts_local_http():
    assert _validate_target("http://127.0.0.1:8080", {"127.0.0.1"}) == "http://127.0.0.1:8080"


def test_hostname_comparison_is_case_insensitive_and_ignores_trailing_dot():
    assert _validate_target("https://EXAMPLE.com.", {"example.com"}) == "https://EXAMPLE.com."


@pytest.mark.parametrize("url", [
    "https://user:pass@example.com",
    "https://example.com/path?query=1",
    "https://example.com/path#fragment",
    "https://example.com:99999",
    " https://example.com",
])
def test_rejects_unsafe_or_malformed_base_urls(url):
    with pytest.raises(ValueError):
        _validate_target(url, {"example.com"})


def test_requires_nonempty_allowlist():
    with pytest.raises(ValueError, match="At least one"):
        _validate_target("https://example.com", set())


def test_rejects_duplicate_ids(tmp_path):
    cfg = write_config(tmp_path, """cases:
  - {id: same, method: GET, path: /a, role: TOKEN, expected_status: 200}
  - {id: same, method: GET, path: /b, role: TOKEN, expected_status: 403}
""")
    with pytest.raises(ValueError, match="Duplicate"):
        load_cases(cfg)


def test_rejects_mutating_method(tmp_path):
    cfg = write_config(tmp_path, """cases:
  - {id: bad, method: DELETE, path: /a, role: TOKEN, expected_status: 204}
""")
    with pytest.raises(ValueError, match="method"):
        load_cases(cfg)


@pytest.mark.parametrize("case_path", ["relative", "//evil.example/path", "/a\\\\b", "/a?x=1", "/a#frag", "/a\\u000aHeader: x"])
def test_rejects_unsafe_paths(tmp_path, case_path):
    cfg = write_config(tmp_path, f"""cases:
  - id: unsafe-path
    method: GET
    path: "{case_path}"
    role: TOKEN
    expected_status: 200
""")
    with pytest.raises(ValueError, match="path"):
        load_cases(cfg)


@pytest.mark.parametrize("role", ["TOKEN-NAME", "1TOKEN", "TOKEN NAME", ""])
def test_rejects_invalid_environment_variable_names(tmp_path, role):
    cfg = write_config(tmp_path, f"""cases:
  - id: invalid-role
    method: GET
    path: /profile
    role: "{role}"
    expected_status: 200
""")
    with pytest.raises(ValueError, match="role"):
        load_cases(cfg)


@pytest.mark.parametrize("status", ["true", "99", "600", "-1"])
def test_rejects_invalid_expected_status(tmp_path, status):
    cfg = write_config(tmp_path, f"""cases:
  - id: invalid-status
    method: GET
    path: /profile
    role: TOKEN
    expected_status: {status}
""")
    with pytest.raises(ValueError, match="expected_status"):
        load_cases(cfg)


def test_rejects_non_mapping_yaml_root(tmp_path):
    cfg = write_config(tmp_path, "- not-a-mapping")
    with pytest.raises(ValueError, match="root"):
        load_cases(cfg)


def test_rejects_unhashable_case_id(tmp_path):
    cfg = write_config(tmp_path, """cases:
  - id: [not, scalar]
    method: GET
    path: /profile
    role: TOKEN
    expected_status: 200
""")
    with pytest.raises(ValueError, match="id"):
        load_cases(cfg)


def test_run_cases_against_local_server_and_missing_token(tmp_path, monkeypatch):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/private":
                status = 200 if self.headers.get("Authorization") == "Bearer demo-token" else 401
            else:
                status = 404
            self.send_response(status)
            self.end_headers()

        def log_message(self, *_args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        monkeypatch.setenv("GOOD_TOKEN", "demo-token")
        monkeypatch.delenv("MISSING_TOKEN", raising=False)
        cfg = write_config(tmp_path, """cases:
  - id: authorized-user
    method: GET
    path: /private
    role: GOOD_TOKEN
    expected_status: 200
  - id: missing-credential
    method: GET
    path: /private
    role: MISSING_TOKEN
    expected_status: 401
""")
        results = run_cases(cfg, f"http://127.0.0.1:{server.server_port}", {"127.0.0.1"})
        assert [result.passed for result in results] == [True, False]
        assert results[0].actual_status == 200
        assert results[1].actual_status is None
        assert "Missing environment variable" in results[1].message
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)



def test_rejects_control_characters_in_base_url():
    with pytest.raises(ValueError, match="whitespace or control"):
        _validate_target("https://example.com\\n@evil.test", {"example.com"})


def test_response_header_assertion_is_enforced(tmp_path, monkeypatch):
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from threading import Thread

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()

        def log_message(self, *_args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        monkeypatch.setenv("HEADER_TOKEN", "synthetic-token")
        config = write_config(tmp_path, """cases:
  - id: response-header-check
    method: GET
    path: /profile
    role: HEADER_TOKEN
    expected_status: 200
    expected_headers:
      X-Content-Type-Options: nosniff
      X-Frame-Options: DENY
""")
        result = run_cases(
            config,
            f"http://127.0.0.1:{server.server_port}",
            {"127.0.0.1"},
        )[0]
        assert result.passed is False
        assert result.actual_status == 200
        assert result.header_failures == ["X-Frame-Options"]
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_expands_role_matrix_into_independent_cases(tmp_path):
    config = write_config(tmp_path, """cases:
  - id: cross-account-profile
    method: GET
    path: /api/users/synthetic-user-b
    description: Cross-account access policy
    role_matrix:
      - suffix: user-a
        role: TEST_USER_A_TOKEN
        expected_status: 403
      - suffix: administrator
        role: TEST_ADMIN_TOKEN
        expected_status: 200
""")
    cases = load_cases(config)
    assert [case["id"] for case in cases] == [
        "cross-account-profile-user-a",
        "cross-account-profile-administrator",
    ]
    assert [case["role"] for case in cases] == [
        "TEST_USER_A_TOKEN",
        "TEST_ADMIN_TOKEN",
    ]
    assert [case["expected_status"] for case in cases] == [403, 200]


def test_rejects_role_matrix_combined_with_single_role(tmp_path):
    config = write_config(tmp_path, """cases:
  - id: conflicting-matrix
    method: GET
    path: /profile
    role: USER_TOKEN
    expected_status: 200
    role_matrix:
      - {suffix: user, role: USER_TOKEN, expected_status: 200}
""")
    with pytest.raises(ValueError, match="cannot be combined"):
        load_cases(config)


def test_rejects_duplicate_role_matrix_suffixes(tmp_path):
    config = write_config(tmp_path, """cases:
  - id: duplicate-matrix
    method: GET
    path: /profile
    role_matrix:
      - {suffix: user, role: USER_A_TOKEN, expected_status: 200}
      - {suffix: user, role: USER_B_TOKEN, expected_status: 403}
""")
    with pytest.raises(ValueError, match="Duplicate case id"):
        load_cases(config)
