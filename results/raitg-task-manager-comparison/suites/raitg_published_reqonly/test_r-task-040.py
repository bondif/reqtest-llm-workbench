from app.main import app
from fastapi.testclient import TestClient

def test_openapi_contains_all_required_task_schemas():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    body = r.json()
    schemas = body.get("components", {}).get("schemas", {})
    assert "TaskCreate" in schemas, f"TaskCreate missing from schemas: {list(schemas.keys())}"
    assert "TaskUpdate" in schemas, f"TaskUpdate missing from schemas: {list(schemas.keys())}"
    assert "Task" in schemas, f"Task missing from schemas: {list(schemas.keys())}"

test_openapi_contains_all_required_task_schemas()

from app.main import app
from fastapi.testclient import TestClient

def test_openapi_does_not_contain_fabricated_schema():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    body = r.json()
    schemas = body.get("components", {}).get("schemas", {})
    assert "TaskDeleteRequest" not in schemas, "Unexpected schema TaskDeleteRequest found"
    assert "NonExistentSchema" not in schemas, "Unexpected schema NonExistentSchema found"

test_openapi_does_not_contain_fabricated_schema()

from app.main import app
from fastapi.testclient import TestClient

def test_openapi_schemas_have_minimum_required_count_and_exact_names():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    body = r.json()
    schemas = body.get("components", {}).get("schemas", {})
    # Boundary: must have AT LEAST 3 schemas (the three required ones)
    assert len(schemas) >= 3, f"Expected >= 3 schemas, got {len(schemas)}"
    for name in ("TaskCreate", "TaskUpdate", "Task"):
        assert name in schemas, f"{name} missing"
        schema_obj = schemas[name]
        has_structure = ("properties" in schema_obj or "type" in schema_obj or "$ref" in schema_obj)
        assert has_structure, f"{name} schema has no 'properties', 'type', or '$ref': {schema_obj}"

test_openapi_schemas_have_minimum_required_count_and_exact_names()

from app.main import app
from fastapi.testclient import TestClient

def test_openapi_endpoint_returns_exact_200_not_redirect_or_error():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    ct = r.headers.get("content-type", "")
    assert "application/json" in ct, f"Unexpected content-type: {ct}"
    body = r.json()
    assert "openapi" in body, "'openapi' version key missing from spec"
    assert "paths" in body, "'paths' key missing from spec"
    assert "components" in body, "'components' key missing from spec"

test_openapi_endpoint_returns_exact_200_not_redirect_or_error()

from app.main import app
from fastapi.testclient import TestClient

def test_openapi_task_create_schema_has_required_fields():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    body = r.json()
    schemas = body.get("components", {}).get("schemas", {})
    assert "TaskCreate" in schemas
    tc = schemas["TaskCreate"]
    assert "title" in tc, f"TaskCreate missing 'title': {tc}"
    assert tc["title"] == "TaskCreate", f"Expected title 'TaskCreate', got '{tc['title']}'"
    props = tc.get("properties", {})
    assert len(props) >= 1, f"TaskCreate.properties must have >= 1 entry, got {len(props)}"

test_openapi_task_create_schema_has_required_fields()

from app.main import app
from fastapi.testclient import TestClient

def test_openapi_wrong_method_returns_405():
    client = TestClient(app, raise_server_exceptions=False)
    r = client.post("/openapi.json")
    assert r.status_code != 200, f"POST /openapi.json should not return 200, got {r.status_code}"
    assert r.status_code >= 400, f"Expected 4xx for wrong method, got {r.status_code}"

test_openapi_wrong_method_returns_405()