import json

from reqtest import cli
from reqtest.api_contract import lint_generated_test, retrieve_openapi_operations


def _requirement():
    spec = {
        "openapi": "3.0.0",
        "servers": [{"url": "https://api.example.test/v1"}],
        "paths": {
            "/pets": {"post": {"requestBody": {"content": {"application/json": {
                "schema": {"$ref": "#/components/schemas/Pet"}
            }}}}},
            "/pets/{petId}": {"get": {}},
        },
        "components": {"schemas": {"Pet": {"properties": {"id": {"type": "integer"}}}}},
    }
    return "Create a unique pet and retrieve it.\n\n" + \
        "API specification supplied by APITestGenie example (Swagger/OpenAPI):\n" + json.dumps(spec)


def test_contract_lint_detects_endpoint_host_id_timeout_and_credential_issues():
    source = """
const BASE_URL = 'http://localhost:3000';
const token = process.env.PETSTORE_TOKEN;
await axios.post('/unlisted', {name: 'pet'});
await axios.get('/pets/1');
"""
    issues = lint_generated_test(_requirement(), source)
    assert any("differs from the OpenAPI server" in issue for issue in issues)
    assert any("not listed in the OpenAPI paths" in issue for issue in issues)
    assert any("bounded timeout" in issue for issue in issues)
    assert any("credential variable" in issue for issue in issues)
    assert any("does not assign an id" in issue for issue in issues)


def test_contract_lint_accepts_documented_server_and_stateful_unique_create_read():
    source = """
const baseURL = 'https://api.example.test/v1';
const pet = { id: Date.now(), name: 'pet' };
await axios.post('/pets', pet, {timeout: 5000});
await axios.get(`/pets/${pet.id}`, {timeout: 5000});
"""
    assert lint_generated_test(_requirement(), source) == []


def test_contract_lint_can_check_a_runner_configured_base_url():
    source = "const BASE_URL = 'https://wrong.example.test/v1';"
    issues = lint_generated_test(_requirement(), source,
                                 expected_api_base_url="https://api.example.test/v1")
    assert any("configured API host" in issue for issue in issues)


def test_contract_lint_accepts_local_runner_base_for_local_benchmark_service():
    requirement = ("List items.\n\nAPI specification supplied by APITestGenie example (Swagger/OpenAPI):\n"
                   + json.dumps({"openapi": "3.0.0", "paths": {"/items": {"get": {}}}}))
    source = 'BASE_URL = "http://localhost:3000/api"\nrequests.get(BASE_URL + "/items", timeout=20)'
    assert lint_generated_test(requirement, source,
                               expected_api_base_url="http://localhost:3000/api") == []


def test_contract_lint_detects_wrong_http_method_for_documented_path():
    requirement = _requirement()
    source = 'requests.get("/pets", timeout=10)'
    issues = lint_generated_test(requirement, source)
    assert any("GET request" in issue and "available methods: POST" in issue for issue in issues)


def test_contract_lint_flags_unrequested_parameterized_duplication():
    source = "@pytest.mark.parametrize('user', ['a', 'b'])\ndef test_access(user):\n    pass"
    issues = lint_generated_test(_requirement(), source)
    assert any("unnecessary pytest parametrization" in issue for issue in issues)


def test_contract_lint_recognizes_requests_timeout_keyword():
    requirement = ("List items.\n\nAPI specification supplied by APITestGenie example (Swagger/OpenAPI):\n"
                   + json.dumps({"openapi": "3.0.0", "paths": {"/items": {"get": {}}}}))
    source = ('BASE_URL = "http://localhost:3000/api"\n'
              'requests.get(BASE_URL + "/items", timeout=TIMEOUT)')
    assert lint_generated_test(requirement, source,
                               expected_api_base_url="http://localhost:3000/api") == []


def test_contract_lint_detects_missing_openapi_server_prefix_in_effective_request_url():
    spec = {"openapi": "3.0.0", "servers": [{"url": "http://127.0.0.1:3000/api"}],
            "paths": {"/users": {"post": {}}}}
    requirement = "Create a user.\n\nAPI specification supplied by APITestGenie example (Swagger/OpenAPI):\n" + json.dumps(spec)
    source = ('BASE_URL = "http://127.0.0.1:3000"\n'
              'url = f"{BASE_URL}/users"\n'
              'requests.post(url, json={"user": {}}, timeout=20)')
    issues = lint_generated_test(requirement, source,
                                 expected_api_base_url="http://127.0.0.1:3000")
    assert any("missing the OpenAPI server prefix '/api'" in issue for issue in issues)


def test_contract_lint_catches_uuid_name_that_exceeds_openapi_max_length():
    spec = {
        "openapi": "3.0.0", "paths": {"/categories": {"post": {
            "requestBody": {"content": {"application/json": {"schema": {
                "type": "object", "properties": {"name": {"type": "string", "maxLength": 30}}
            }}}},
        }}}
    }
    requirement = ("Create a category with a name of at most 30 characters.\n\n"
                  "API specification supplied by APITestGenie example (Swagger/OpenAPI):\n"
                  + json.dumps(spec))
    source = '''
import uuid
import requests
BASE_URL = "http://127.0.0.1:5277"
category_name = f"cat-{uuid.uuid4()}"
response = requests.post(f"{BASE_URL}/categories", json={"name": category_name}, timeout=20)
assert response.status_code == 200
'''
    issues = lint_generated_test(requirement, source)
    assert any("at least 40 characters" in issue and "maxLength 30" in issue for issue in issues)


def test_contract_lint_preserves_intentional_too_long_negative_request():
    spec = {
        "openapi": "3.0.0", "paths": {"/products": {"post": {
            "requestBody": {"content": {"application/json": {"schema": {
                "type": "object", "properties": {"name": {"type": "string", "maxLength": 50}}
            }}}},
        }}}
    }
    requirement = ("Reject a 51-character product name.\n\n"
                  "API specification supplied by APITestGenie example (Swagger/OpenAPI):\n"
                  + json.dumps(spec))
    source = '''
import requests
BASE_URL = "http://127.0.0.1:5277"
long_name = "a" * 51
response = requests.post(f"{BASE_URL}/products", json={"name": long_name}, timeout=20)
assert response.status_code == 400
'''
    issues = lint_generated_test(requirement, source)
    assert not any("maxLength" in issue for issue in issues)


def test_lint_contract_cli_returns_nonzero_for_findings_and_zero_when_clean(tmp_path, capsys):
    spec = {
        "openapi": "3.0.0", "paths": {"/categories": {"post": {
            "requestBody": {"content": {"application/json": {"schema": {
                "type": "object", "properties": {"name": {"type": "string", "maxLength": 30}}
            }}}},
        }}}
    }
    requirement = ("Create a category.\n\nAPI specification supplied by APITestGenie example "
                  "(Swagger/OpenAPI):\n" + json.dumps(spec))
    overlong = '''
import uuid
import requests
BASE_URL = "https://api.example.test"
name = f"category-{uuid.uuid4()}"
response = requests.post(f"{BASE_URL}/categories", json={"name": name}, timeout=10)
assert response.status_code == 200
'''
    clean = overlong.replace('f"category-{uuid.uuid4()}"', '"cat"')
    requirement_path = tmp_path / "requirement.txt"
    source_path = tmp_path / "test.py"
    requirement_path.write_text(requirement, encoding="utf-8")
    source_path.write_text(overlong, encoding="utf-8")
    assert cli.main(["lint-contract", str(requirement_path), str(source_path)]) == 1
    assert '"passed_static_triage": false' in capsys.readouterr().out
    source_path.write_text(clean, encoding="utf-8")
    assert cli.main(["lint-contract", str(requirement_path), str(source_path)]) == 0
    assert '"passed_static_triage": true' in capsys.readouterr().out


def test_contract_lint_accepts_openapi_prefix_in_base_url_and_request_path():
    spec = {"openapi": "3.0.0", "servers": [{"url": "http://127.0.0.1:3000/api"}],
            "paths": {"/users": {"post": {}}}}
    requirement = "Create a user.\n\nAPI specification supplied by APITestGenie example (Swagger/OpenAPI):\n" + json.dumps(spec)
    source = ('BASE_URL = "http://127.0.0.1:3000/api"\n'
              'url = f"{BASE_URL}/users"\n'
              'requests.post(url, json={"user": {}}, timeout=20)')
    assert lint_generated_test(requirement, source,
                               expected_api_base_url="http://127.0.0.1:3000/api") == []


def test_contract_lint_uses_documented_id_mismatch_to_check_update_body():
    spec = {
        "openapi": "3.0.0", "servers": [{"url": "http://127.0.0.1:5000"}],
        "paths": {"/todos/{id}": {"put": {
            "parameters": [{"name": "id", "in": "path", "required": True}],
            "requestBody": {"content": {"application/json": {"schema": {
                "type": "object", "properties": {"id": {"type": "integer"},
                                                     "title": {"type": "string"}}}}}},
            "responses": {"200": {"description": "Updated"},
                          "400": {"description": "Bad Request - ID mismatch"}},
        }}}
    }
    requirement = "Update a todo by ID.\n\nAPI specification supplied by APITestGenie example (Swagger/OpenAPI):\n" + json.dumps(spec)
    missing = ('BASE_URL = "http://127.0.0.1:5000"\n'
               'update_url = f"{BASE_URL}/todos/{todo_id}"\n'
               'requests.put(update_url, json={"title": "Updated"}, timeout=20)')
    issues = lint_generated_test(requirement, missing)
    assert any("ID-mismatch error" in issue and "same id as the path parameter" in issue for issue in issues)

    matching = missing.replace('{"title": "Updated"}', '{"id": todo_id, "title": "Updated"}')
    assert not any("ID-mismatch error" in issue for issue in lint_generated_test(requirement, matching))


def test_openapi_retrieval_keeps_path_parameters_and_id_mismatch_response():
    spec = {"openapi": "3.0.0", "paths": {"/todos/{id}": {"put": {
        "summary": "Update todo by ID",
        "parameters": [{"name": "id", "in": "path", "required": True}],
        "requestBody": {"content": {"application/json": {"schema": {
            "type": "object", "properties": {"id": {"type": "integer"}}}}}},
        "responses": {"400": {"description": "ID mismatch"}, "200": {"description": "Updated"}},
    }}}}
    context = retrieve_openapi_operations("Update todo by ID", spec)
    operation = next(row for row in context["operations"] if row["method"] == "PUT")
    assert operation["parameters"][0]["name"] == "id"
    assert operation["errorResponses"]["400"]["description"] == "ID mismatch"


def test_openapi_retrieval_preserves_max_length_for_generator_linter():
    spec = {"openapi": "3.0.0", "paths": {"/categories": {"post": {"summary": "Create category",
        "requestBody": {"content": {"application/json": {"schema": {
            "type": "object", "properties": {"name": {"type": "string", "maxLength": 30}}
        }}}}
    }}}}
    context = retrieve_openapi_operations("Create a category", spec)
    operation = next(row for row in context["operations"]
                     if row["method"] == "POST" and row["path"] == "/categories")
    assert operation["requestBody"]["content"]["application/json"]["properties"]["name"]["maxLength"] == 30


def test_contract_lint_flags_unprotected_similar_operation_for_privileged_requirement():
    spec = {
        "openapi": "3.0.0",
        "paths": {
            "/api/v1/private/users/": {"post": {"summary": "Create User", "operationId": "private-create_user"}},
            "/api/v1/users/": {"post": {"summary": "Create User", "operationId": "users-create_user",
                                          "security": [{"BearerAuth": []}]}},
        },
    }
    requirement = ("Authenticate as the superuser, obtain an access token, and use it to create a user.\n\n"
                   "API specification supplied by APITestGenie example (Swagger/OpenAPI):\n" + json.dumps(spec))
    source = ('BASE_URL = "http://127.0.0.1:8000"\n'
              'create_user_url = f"{BASE_URL}/api/v1/private/users/"\n'
              'headers = {"Authorization": f"Bearer {token}"}\n'
              'requests.post(create_user_url, json=payload, headers=headers, timeout=20)')
    issues = lint_generated_test(requirement, source, expected_api_base_url="http://127.0.0.1:8000")
    assert any("unprotected operation" in issue and "/api/v1/users/" in issue for issue in issues)
