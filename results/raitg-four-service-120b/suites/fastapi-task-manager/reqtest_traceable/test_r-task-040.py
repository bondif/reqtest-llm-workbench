import json
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
OPENAPI_PATHS = ["/openapi.json", "/swagger.json"]  # Uncertainty: exact path may vary


def fetch_openapi_spec():
    """
    Retrieve the OpenAPI specification from the service.
    Tries common endpoints; fails if none return a successful response.
    """
    for path in OPENAPI_PATHS:
        try:
            resp = requests.get(f"{BASE_URL}{path}", timeout=20)
        except requests.RequestException as e:
            # Network or timeout error – continue trying other paths
            continue
        if resp.status_code in (200, 201, 202, 203, 204):
            try:
                return resp.json()
            except json.JSONDecodeError:
                # Not a JSON document – try next path
                continue
    pytest.fail("Unable to retrieve OpenAPI specification from any known endpoint.")


def test_task_schemas_documented():
    """
    Requirement: The system shall document TaskCreate, TaskUpdate, and Task schemas in the OpenAPI spec.
    """
    spec = fetch_openapi_spec()

    # Verify the spec contains the 'components' section with 'schemas'
    assert isinstance(spec, dict), "OpenAPI spec should be a JSON object."
    components = spec.get("components")
    assert components is not None, "'components' section missing in OpenAPI spec."
    schemas = components.get("schemas")
    assert schemas is not None, "'schemas' section missing under 'components' in OpenAPI spec."
    assert isinstance(schemas, dict), "'schemas' should be a dictionary."

    # Expected schema names
    expected_schemas = {"TaskCreate", "TaskUpdate", "Task"}

    missing = expected_schemas - schemas.keys()
    assert not missing, f"The following required schemas are missing from the OpenAPI spec: {missing}"
