import requests
import pytest

BASE_URL = "http://testserver"

def test_openapi_spec_served():
    """The system shall serve an OpenAPI 3.x JSON specification at GET /openapi.json."""
    url = f"{BASE_URL}/openapi.json"
    response = requests.get(url, timeout=20)

    # Assert that the response status code is 200 (successful)
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"

    # Assert that the response is JSON
    content_type = response.headers.get("Content-Type", "")
    assert content_type.startswith("application/json"), (
        f"Expected Content-Type application/json, got '{content_type}'"
    )

    # Parse the JSON payload
    try:
        spec = response.json()
    except ValueError as exc:
        pytest.fail(f"Response body is not valid JSON: {exc}")

    # Assert that the top-level keys expected in an OpenAPI 3.x spec are present
    assert "openapi" in spec, "Missing 'openapi' key in the specification"
    assert spec["openapi"] == "3.1.0", f"Expected openapi version '3.1.0', got '{spec['openapi']}'"

    assert "info" in spec, "Missing 'info' key in the specification"
    assert "paths" in spec, "Missing 'paths' key in the specification"

    # Verify that the spec contains the documented paths
    expected_paths = ["/", "/tasks/", "/tasks/{task_id}"]
    for path in expected_paths:
        assert path in spec["paths"], f"Expected path '{path}' to be present in the specification"

    # Optional: ensure that the components section exists (as defined in the spec)
    assert "components" in spec, "Missing 'components' key in the specification"

    # Optional: check that the Task schema is defined
    task_schema = spec["components"]["schemas"].get("Task")
    assert task_schema is not None, "Missing 'Task' schema in components.schemas"

    # Optional: verify that the TaskCreate schema is defined
    task_create_schema = spec["components"]["schemas"].get("TaskCreate")
    assert task_create_schema is not None, "Missing 'TaskCreate' schema in components.schemas"

    # Optional: verify that the TaskUpdate schema is defined
    task_update_schema = spec["components"]["schemas"].get("TaskUpdate")
    assert task_update_schema is not None, "Missing 'TaskUpdate' schema in components.schemas"
