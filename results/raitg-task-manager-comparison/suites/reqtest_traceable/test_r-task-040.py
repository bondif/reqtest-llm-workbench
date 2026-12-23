import json
import requests
import pytest

BASE_URL = "http://testserver"

# The OpenAPI specification is typically exposed at /openapi.json or /openapi.
# This test assumes the spec is available at /openapi.json. If the service uses a
# different path, adjust the URL accordingly.
SPEC_ENDPOINT = f"{BASE_URL}/openapi.json"

@pytest.mark.timeout(20)
def test_openapi_documents_task_schemas():
    """
    Verify that the OpenAPI specification documents the TaskCreate, TaskUpdate,
    and Task schemas as required by the system specification.
    """
    # Fetch the OpenAPI spec
    response = requests.get(SPEC_ENDPOINT, timeout=20)
    response.raise_for_status()

    try:
        spec = response.json()
    except json.JSONDecodeError as exc:
        pytest.fail(f"OpenAPI spec is not valid JSON: {exc}")

    # Basic sanity checks
    assert "openapi" in spec, "OpenAPI spec missing 'openapi' field"
    assert "components" in spec, "OpenAPI spec missing 'components' field"
    assert "schemas" in spec["components"], "OpenAPI spec missing 'components.schemas' field"

    schemas = spec["components"]["schemas"]

    # Requirement: system shall document TaskCreate, TaskUpdate, and Task schemas
    for schema_name in ("TaskCreate", "TaskUpdate", "Task"):
        assert schema_name in schemas, f"Schema '{schema_name}' not found in OpenAPI spec"

    # Optional: verify that each schema is an object with a title
    for schema_name in ("TaskCreate", "TaskUpdate", "Task"):
        schema = schemas[schema_name]
        assert isinstance(schema, dict), f"Schema '{schema_name}' is not a dict"
        assert schema.get("type") == "object", f"Schema '{schema_name}' is not of type 'object'"
        assert "title" in schema, f"Schema '{schema_name}' missing 'title' field"

    # The following assertions are based on the provided specification and
    # confirm that the required fields are present. These are not strictly
    # required by the natural-language requirement but provide additional
    # confidence that the schemas are correctly defined.
    assert "title" in schemas["TaskCreate"]["properties"], "TaskCreate missing 'title' property"
    assert "title" in schemas["Task"]["properties"], "Task missing 'title' property"
    assert "completed" in schemas["TaskCreate"]["properties"], "TaskCreate missing 'completed' property"
    assert "completed" in schemas["Task"]["properties"], "Task missing 'completed' property"

    # Ensure that the required fields for TaskCreate are correctly specified
    required_create = schemas["TaskCreate"].get("required", [])
    assert "title" in required_create, "TaskCreate 'required' does not include 'title'"

    # Ensure that the required fields for Task are correctly specified
    required_task = schemas["Task"].get("required", [])
    assert "title" in required_task, "Task 'required' does not include 'title'"
    assert "id" in required_task, "Task 'required' does not include 'id'"
    assert "created_at" in required_task, "Task 'required' does not include 'created_at'"

    # If the test reaches this point, the OpenAPI spec documents the required schemas.
