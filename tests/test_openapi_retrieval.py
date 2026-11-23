import json

from reqtest.api_contract import retrieve_openapi_operations


def test_retrieves_relevant_operations_and_resolves_request_response_schemas():
    spec = {
        "openapi": "3.1.0",
        "servers": [{"url": "https://api.example.test/v1"}],
        "paths": {
            "/users/login": {"post": {
                "operationId": "loginUser", "summary": "Authenticate user with email and password",
                "requestBody": {"required": True, "content": {"application/json": {
                    "schema": {"$ref": "#/components/schemas/Login"}}}},
                "responses": {"200": {"description": "Logged in", "content": {"application/json": {
                    "schema": {"$ref": "#/components/schemas/Token"}}}}},
            }},
            "/items/": {"post": {
                "operationId": "createItem", "summary": "Create item",
                "requestBody": {"required": True, "content": {"application/json": {
                    "schema": {"$ref": "#/components/schemas/ItemCreate"}}}},
                "responses": {"200": {"description": "Item created", "content": {"application/json": {
                    "schema": {"$ref": "#/components/schemas/ItemPublic"}}}}},
            }},
            "/admin/audit": {"get": {"operationId": "auditAdmin", "summary": "List admin audit events"}},
        },
        "components": {"schemas": {
            "Login": {"type": "object", "required": ["username", "password"], "properties": {
                "username": {"type": "string"}, "password": {"type": "string"}}},
            "Token": {"type": "object", "properties": {"access_token": {"type": "string"}}},
            "ItemCreate": {"type": "object", "required": ["title"], "properties": {
                "title": {"type": "string"}, "description": {"type": "string"}}},
            "ItemPublic": {"type": "object", "required": ["id", "title", "owner_id"], "properties": {
                "id": {"type": "integer"}, "title": {"type": "string"}, "owner_id": {"type": "integer"}}},
        }},
    }
    result = retrieve_openapi_operations(
        "Register a user, authenticate using email and password, create an item with title and description, and check owner_id.",
        spec,
    )
    paths = {operation["path"] for operation in result["operations"]}
    assert "/users/login" in paths
    assert "/items/" in paths
    assert "/admin/audit" not in paths
    item = next(row for row in result["operations"] if row["path"] == "/items/")
    assert item["requestBody"]["content"]["application/json"]["required"] == ["title"]
    assert item["successResponses"]["200"]["content"]["application/json"]["properties"]["owner_id"]["type"] == "integer"
    assert result["servers"] == ["https://api.example.test/v1"]


def test_retrieval_does_not_truncate_large_openapi_before_selecting_matching_path():
    paths = {f"/unrelated/{index}": {"get": {"summary": f"Unrelated operation number {index} lots of fields"}}
             for index in range(500)}
    paths["/widgets/{widget_id}"] = {"get": {"operationId": "getWidget", "summary": "Retrieve widget by widget id"}}
    spec = {"openapi": "3.1.0", "servers": [{"url": "https://example.test"}], "paths": paths}
    assert len(json.dumps(spec)) > 24_000
    result = retrieve_openapi_operations("Retrieve widget 123 by widget id", spec, limit=4)
    assert result["operations"][0]["path"] == "/widgets/{widget_id}"
    assert len(json.dumps(result)) < 14_000


def test_retrieval_resolves_nested_request_body_refs():
    spec = {
        "servers": [{"url": "https://example.test"}],
        "paths": {"/users": {"post": {
            "summary": "Register a user",
            "requestBody": {"$ref": "#/components/requestBodies/NewUser"},
            "responses": {"201": {"description": "Created"}},
        }}},
        "components": {
            "requestBodies": {"NewUser": {"required": True, "content": {"application/json": {
                "schema": {"$ref": "#/components/schemas/Envelope"}}}}},
            "schemas": {
                "Envelope": {"type": "object", "properties": {"user": {"$ref": "#/components/schemas/User"}}},
                "User": {"type": "object", "required": ["username", "email", "password"], "properties": {
                    "username": {"type": "string"}, "email": {"type": "string"}, "password": {"type": "string"}}},
            },
        },
    }
    context = retrieve_openapi_operations("Register user using email and password", spec)
    props = context["operations"][0]["requestBody"]["content"]["application/json"]["properties"]["user"]["properties"]
    assert {"username", "email", "password"}.issubset(props)


def test_retrieval_adds_login_prerequisites_and_exact_security_schemes():
    spec = {
        "openapi": "3.0.0", "paths": {
            "/items/": {"post": {"summary": "Create an item", "security": [{"BearerAuth": []}]}},
            "/login/access-token": {"post": {"summary": "Login and issue an access token"}},
            **{f"/unrelated/{n}": {"get": {"summary": f"unrelated endpoint {n}"}} for n in range(20)},
        },
        "components": {"securitySchemes": {
            "BearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"},
        }},
    }
    context = retrieve_openapi_operations("Read an item while authenticated as a superuser, then create an item", spec, limit=2)
    assert "/login/access-token" in {row["path"] for row in context["operations"]}
    assert context["securitySchemes"]["BearerAuth"] == {
        "type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
    create = next(row for row in context["operations"] if row["path"] == "/items/")
    assert create["security"] == [{"BearerAuth": []}]


def test_retrieval_preserves_openapi_31_union_types_and_nullability():
    spec = {"paths": {"/items": {"post": {"summary": "Create item", "requestBody": {
        "content": {"application/json": {"schema": {"type": "object", "properties": {
            "description": {"anyOf": [{"type": "string"}, {"type": "null"}]}}}}}}}},
    }}
    context = retrieve_openapi_operations("Create an item", spec)
    prop = context["operations"][0]["requestBody"]["content"]["application/json"]["properties"]["description"]
    assert prop["type"] == "string"
    assert prop["nullable"] is True
