import pytest
from authz_kit.runner import load_cases, _validate_target


def test_rejects_non_allowlisted_host():
    with pytest.raises(ValueError, match="not allow-listed"):
        _validate_target("https://example.com", {"localhost"})


def test_rejects_plain_http_remote_host():
    with pytest.raises(ValueError, match="Plain HTTP"):
        _validate_target("http://example.com", {"example.com"})


def test_accepts_local_http():
    assert _validate_target("http://127.0.0.1:8080", {"127.0.0.1"}) == "http://127.0.0.1:8080"


def test_rejects_duplicate_ids(tmp_path):
    cfg = tmp_path / "cases.yaml"
    cfg.write_text('''cases:
  - {id: same, method: GET, path: /a, role: TOKEN, expected_status: 200}
  - {id: same, method: GET, path: /b, role: TOKEN, expected_status: 403}
''')
    with pytest.raises(ValueError, match="Duplicate"):
        load_cases(cfg)


def test_rejects_mutating_method(tmp_path):
    cfg = tmp_path / "cases.yaml"
    cfg.write_text('''cases:
  - {id: bad, method: DELETE, path: /a, role: TOKEN, expected_status: 204}
''')
    with pytest.raises(ValueError, match="not allowed"):
        load_cases(cfg)
