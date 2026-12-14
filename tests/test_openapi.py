import pytest

from authz_kit.openapi import generate_cases, write_cases
from authz_kit.runner import load_cases


def write_spec(tmp_path, content):
    path = tmp_path / "openapi.yaml"
    path.write_text(content, encoding="utf-8")
    return path


def test_generates_annotated_get_case_with_encoded_path_parameter(tmp_path):
    spec = write_spec(tmp_path, """openapi: 3.1.0
info: {title: Demo API, version: '1.0'}
paths:
  /users/{userId}:
    get:
      summary: Read user
      x-authz-regression:
        checks:
          - id: user-cannot-read-other-profile
            role: USER_A_TOKEN
            expected_status: 403
            path_params:
              userId: 'user/other'
""")
    cases = generate_cases(spec)
    assert cases == [{
        "id": "user-cannot-read-other-profile",
        "method": "GET",
        "path": "/users/user%2Fother",
        "role": "USER_A_TOKEN",
        "expected_status": 403,
        "description": "Read user",
    }]


def test_ignores_unannotated_operations(tmp_path):
    spec = write_spec(tmp_path, """openapi: 3.0.3
paths:
  /health:
    get:
      summary: Health check
""")
    with pytest.raises(ValueError, match="No annotated"):
        generate_cases(spec)


def test_rejects_annotated_mutating_method(tmp_path):
    spec = write_spec(tmp_path, """openapi: 3.0.3
paths:
  /users:
    delete:
      x-authz-regression:
        checks:
          - {id: delete-check, role: ADMIN_TOKEN, expected_status: 204}
""")
    with pytest.raises(ValueError, match="mutating"):
        generate_cases(spec)


def test_requires_explicit_values_for_path_parameters(tmp_path):
    spec = write_spec(tmp_path, """openapi: 3.0.0
paths:
  /users/{userId}:
    get:
      x-authz-regression:
        checks:
          - {id: missing-param, role: USER_TOKEN, expected_status: 403}
""")
    with pytest.raises(ValueError, match="path_params"):
        generate_cases(spec)


def test_rejects_duplicate_case_ids(tmp_path):
    spec = write_spec(tmp_path, """openapi: 3.1.0
paths:
  /one:
    get:
      x-authz-regression:
        checks:
          - {id: duplicate, role: USER_TOKEN, expected_status: 200}
  /two:
    get:
      x-authz-regression:
        checks:
          - {id: duplicate, role: USER_TOKEN, expected_status: 403}
""")
    with pytest.raises(ValueError, match="Duplicate"):
        generate_cases(spec)


def test_writes_runner_compatible_yaml(tmp_path):
    cases = [{
        "id": "health-check",
        "method": "GET",
        "path": "/health",
        "role": "HEALTH_TOKEN",
        "expected_status": 200,
        "description": "health",
    }]
    output = tmp_path / "generated.yaml"
    write_cases(cases, output)
    assert "cases:" in output.read_text(encoding="utf-8")
    assert load_cases(output)[0]["id"] == "health-check"


def test_rejects_unsafe_openapi_path(tmp_path):
    spec = write_spec(tmp_path, """openapi: 3.1.0
paths:
  //evil.example/path:
    get:
      x-authz-regression:
        checks:
          - {id: unsafe-route, role: USER_TOKEN, expected_status: 200}
""")
    with pytest.raises(ValueError, match="Invalid OpenAPI path"):
        generate_cases(spec)



def test_rejects_non_mapping_path_params(tmp_path):
    spec = write_spec(tmp_path, """openapi: 3.1.0
paths:
  /health:
    get:
      x-authz-regression:
        checks:
          - id: bad-path-params
            role: USER_TOKEN
            expected_status: 200
            path_params: []
""")
    with pytest.raises(ValueError, match="path_params must be a mapping"):
        generate_cases(spec)


def test_repository_openapi_example_generates_three_cases():
    from pathlib import Path

    spec = Path(__file__).parents[1] / "examples" / "openapi.yaml"
    cases = generate_cases(spec)
    assert len(cases) == 3
    assert cases[0]["path"] == "/api/users/synthetic-user-b"
