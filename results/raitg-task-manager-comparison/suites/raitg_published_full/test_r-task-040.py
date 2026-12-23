from app.main import app
from fastapi.testclient import TestClient

def test_openapi_contains_all_three_task_schemas():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    body = r.json()
    schemas = body["components"]["schemas"]
    assert "TaskCreate" in schemas, f"TaskCreate missing; found: {list(schemas.keys())}"
    assert "TaskUpdate" in schemas, f"TaskUpdate missing; found: {list(schemas.keys())}"
    assert "Task" in schemas, f"Task missing; found: {list(schemas.keys())}"

test_openapi_contains_all_three_task_schemas()

from app.main import app
from fastapi.testclient import TestClient

def test_openapi_endpoint_returns_200_not_4xx():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    assert r.status_code != 400
    assert r.status_code != 404
    assert r.status_code != 422
    content_type = r.headers.get("content-type", "")
    assert "application/json" in content_type

test_openapi_endpoint_returns_200_not_4xx()

from app.main import app
from fastapi.testclient import TestClient

def test_task_create_schema_has_exact_fields():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    body = r.json()
    tc_schema = body["components"]["schemas"]["TaskCreate"]
    props = tc_schema.get("properties", {})
    assert "title" in props, f"'title' missing from TaskCreate properties: {list(props.keys())}"
    assert "description" in props, f"'description' missing from TaskCreate properties"
    assert "completed" in props, f"'completed' missing from TaskCreate properties"
    required = tc_schema.get("required", [])
    assert "title" in required, f"'title' not in TaskCreate required: {required}"

test_task_create_schema_has_exact_fields()

from app.main import app
from fastapi.testclient import TestClient

def test_task_update_schema_has_all_optional_fields():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    body = r.json()
    tu_schema = body["components"]["schemas"]["TaskUpdate"]
    props = tu_schema.get("properties", {})
    assert "title" in props, f"'title' missing from TaskUpdate: {list(props.keys())}"
    assert "description" in props, f"'description' missing from TaskUpdate"
    assert "completed" in props, f"'completed' missing from TaskUpdate"
    required = tu_schema.get("required", [])
    assert "title" not in required, "'title' should be optional in TaskUpdate"
    assert "description" not in required, "'description' should be optional in TaskUpdate"
    assert "completed" not in required, "'completed' should be optional in TaskUpdate"

test_task_update_schema_has_all_optional_fields()

from app.main import app
from fastapi.testclient import TestClient

def test_task_response_schema_has_id_created_at_updated_at():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    body = r.json()
    task_schema = body["components"]["schemas"]["Task"]
    props = task_schema.get("properties", {})
    for field in ("id", "created_at", "updated_at", "title", "description", "completed"):
        assert field in props, f"'{field}' missing from Task schema properties: {list(props.keys())}"
    required = task_schema.get("required", [])
    assert "id" in required, f"'id' not in Task required: {required}"
    assert "created_at" in required or "id" in required

test_task_response_schema_has_id_created_at_updated_at()

from app.main import app
from fastapi.testclient import TestClient

def test_openapi_schema_count_includes_at_least_three_task_schemas():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    body = r.json()
    all_schemas = body["components"]["schemas"]
    required_names = {"TaskCreate", "TaskUpdate", "Task"}
    found = required_names & set(all_schemas.keys())
    assert len(found) == 3, f"Expected 3 task schemas, found {len(found)}: {found}"
    assert len(found) != 2
    assert len(found) != 1
    assert len(found) != 0

test_openapi_schema_count_includes_at_least_three_task_schemas()