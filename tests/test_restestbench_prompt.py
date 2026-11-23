from reqtest.restestbench import ReqTestTool


def test_restestbench_temperature_defaults_to_zero(monkeypatch):
    monkeypatch.delenv("REQTEST_TEMPERATURE", raising=False)
    assert ReqTestTool().temperature == 0.0


def test_restestbench_temperature_is_validated(monkeypatch):
    import pytest

    for value in ("not-a-number", "nan", "inf", "-0.1", "2.01"):
        monkeypatch.setenv("REQTEST_TEMPERATURE", value)
        with pytest.raises(ValueError, match="REQTEST_TEMPERATURE"):
            ReqTestTool()


def test_restestbench_temperature_setting_reaches_inference(tmp_path, monkeypatch):
    class Client:
        def __init__(self):
            self.spent_usd = 0.0
            self.temperatures = []

        def generate(self, prompt, temperature=0.0):
            self.temperatures.append(temperature)
            return "def test_placeholder():\n    assert True\n", {"usage": {}}

    monkeypatch.setenv("REQTEST_TEMPERATURE", "0.25")
    monkeypatch.setenv("REQTEST_USE_RUNTIME_OPENAPI", "0")
    tool = ReqTestTool()
    client = Client()
    tool.client = client
    test_path = tmp_path / "test_api.py"
    tool.generate_test("Verify the item response.", str(test_path), str(tmp_path), "missing.json", "", "http://localhost:3000")

    assert client.temperatures == [0.25]
    assert test_path.exists()


def test_contract_base_url_includes_openapi_server_prefix():
    context = '{"servers": ["http://127.0.0.1:3000/api"]}'
    result = ReqTestTool._contract_service_base_url("http://127.0.0.1:3000", context)
    assert result == "http://127.0.0.1:3000/api"


def test_contract_base_url_keeps_runner_origin_and_uses_spec_prefix():
    context = '{"servers": ["http://localhost:3000/api"]}'
    result = ReqTestTool._contract_service_base_url("http://127.0.0.1:3000", context)
    assert result == "http://127.0.0.1:3000/api"


def test_restestbench_prompt_handles_multiple_documented_success_codes(tmp_path, monkeypatch):
    class Client:
        def __init__(self):
            self.prompt = None
            self.spent_usd = 0.0

        def generate(self, prompt, temperature=0.0):
            self.prompt = prompt
            return "def test_placeholder():\n    assert True\n", {"usage": {}}

    monkeypatch.setenv("REQTEST_STRATEGY", "traceable")
    tool = ReqTestTool()
    client = Client()
    tool.client = client
    test_path = tmp_path / "generated" / "test_api.py"
    tool.generate_test(
        "Verify successful login.", str(test_path), str(test_path.parent),
        "missing-openapi-file.json", "reset.sh", "http://localhost:3000/api"
    )

    assert "multiple successful 2xx response codes" in client.prompt
    assert "do not arbitrarily choose only 200 or only 201" in client.prompt
    assert "finite per-request timeout of 20 seconds" in client.prompt
    assert "Use this service base URL: http://127.0.0.1:3000/api" in client.prompt
    assert test_path.exists()


def test_contract_strategy_repairs_static_openapi_findings(tmp_path, monkeypatch):
    import json

    class Client:
        def __init__(self):
            self.prompts = []
            self.spent_usd = 0.0

        def generate(self, prompt, temperature=0.0):
            self.prompts.append(prompt)
            if len(self.prompts) == 1:
                return 'def test_items():\n    requests.get("http://127.0.0.1:3000/unknown")', {"usage": {}}
            return 'def test_items():\n    requests.get("http://127.0.0.1:3000/items", timeout=20)', {"usage": {}}

    spec = tmp_path / "openapi.json"
    spec.write_text(json.dumps({"openapi": "3.0.0", "servers": [{"url": "http://localhost:3000"}],
                                "paths": {"/items": {"get": {}}}}), encoding="utf-8")
    monkeypatch.setenv("REQTEST_STRATEGY", "contract")
    tool = ReqTestTool()
    client = Client()
    tool.client = client
    output = tmp_path / "test_api.py"
    tool.generate_test("List items.", str(output), str(tmp_path), str(spec), "reset.sh", "http://localhost:3000")

    assert len(client.prompts) == 2
    assert "Contract constraints" in client.prompts[0]
    assert "same resource id in the JSON body" in client.prompts[0]
    assert "not listed in the OpenAPI paths" in client.prompts[1]
    assert "bounded timeout" in client.prompts[1]
    assert "timeout=20" in output.read_text(encoding="utf-8")
    audit = json.loads(output.with_suffix(".contract.json").read_text(encoding="utf-8"))
    assert audit["repair_attempts"] == 1
    assert len(audit["initial_findings"]) == 2
    assert audit["remaining_findings"] == []


def test_extract_code_removes_unmatched_closing_fence():
    assert ReqTestTool._extract_code("def test_ok():\n    assert True\n```") == "def test_ok():\n    assert True"


def test_contract_context_prefers_live_openapi_over_stale_cached_schema(tmp_path, monkeypatch):
    import io
    import json

    cached = {"openapi": "3.0.0", "paths": {"/items": {"post": {"requestBody": {
        "content": {"application/json": {"schema": {"type": "object", "properties": {
            "description": {"type": "object"}}}}}}}}}}
    live = {"openapi": "3.0.0", "paths": {"/items": {"post": {"summary": "Create item", "requestBody": {
        "content": {"application/json": {"schema": {"type": "object", "properties": {
            "description": {"type": "string"}}}}}}}}}}
    cached_path = tmp_path / "openapi.json"
    cached_path.write_text(json.dumps(cached), encoding="utf-8")
    monkeypatch.setattr("reqtest.restestbench.urllib.request.urlopen",
                        lambda request, timeout: io.BytesIO(json.dumps(live).encode("utf-8")))
    context = json.loads(ReqTestTool._read_contract_context(str(cached_path), "Create an item",
                                                            "http://localhost:8000/api"))
    assert context["spec_source"] == "live service OpenAPI"
    assert context["runtime_spec_url"] == "http://127.0.0.1:8000/api/openapi.json"
    operation = next(row for row in context["operations"] if row["path"] == "/items")
    assert operation["requestBody"]["content"]["application/json"]["properties"]["description"]["type"] == "string"


def test_contract_context_discovers_openapi_under_versioned_route_prefix(tmp_path, monkeypatch):
    import io
    import json

    cached = {"openapi": "3.0.0", "paths": {"/api/v1/items": {"get": {}}}}
    cached_path = tmp_path / "openapi.json"
    cached_path.write_text(json.dumps(cached), encoding="utf-8")
    requested = []

    def fake_urlopen(request, timeout):
        requested.append(request.full_url)
        if request.full_url == "http://127.0.0.1:8000/api/v1/openapi.json":
            return io.BytesIO(json.dumps({"openapi": "3.1.0", "paths": {"/api/v1/items": {"get": {}}}}).encode())
        raise OSError("not found")

    monkeypatch.setattr("reqtest.restestbench.urllib.request.urlopen", fake_urlopen)
    context = json.loads(ReqTestTool._read_contract_context(str(cached_path), "Read an item",
                                                            "http://localhost:8000"))
    assert context["runtime_spec_url"] == "http://127.0.0.1:8000/api/v1/openapi.json"
    assert context["spec_source"] == "live service OpenAPI"
    assert "http://127.0.0.1:8000/api/v1/openapi.json" in requested


def test_localhost_runner_url_normalizes_to_ipv4_without_changing_remote_hosts():
    assert ReqTestTool._host_routable_service_url("http://localhost:8000/api") == "http://127.0.0.1:8000/api"
    assert ReqTestTool._host_routable_service_url("http://127.0.0.1:8000") == "http://127.0.0.1:8000"
    assert ReqTestTool._host_routable_service_url("https://api.example.test/v1") == "https://api.example.test/v1"


def test_inference_failure_writes_a_diagnostic_sidecar(tmp_path, monkeypatch):
    import json
    import pytest

    class Client:
        spent_usd = 0.0

        def generate(self, prompt, temperature=0.0):
            raise TimeoutError("inference timed out")

    monkeypatch.setenv("REQTEST_STRATEGY", "traceable")
    tool = ReqTestTool()
    tool.client = Client()
    output = tmp_path / "test_api.py"
    with pytest.raises(TimeoutError):
        tool.generate_test("List items", str(output), str(tmp_path), "missing.json", "reset.sh")
    assert "generation failed" in output.read_text(encoding="utf-8")
    error = json.loads(output.with_suffix(".generation-error.json").read_text(encoding="utf-8"))
    assert error["error_type"] == "TimeoutError"
    assert error["error"] == "inference timed out"


def test_empty_inference_response_is_regenerated_once(tmp_path, monkeypatch):
    class Client:
        spent_usd = 0.0

        def __init__(self):
            self.calls = 0

        def generate(self, prompt, temperature=0.0):
            self.calls += 1
            if self.calls == 1:
                return "", {"usage": {}}
            return "def test_items():\n    assert True\n", {"usage": {}}

    monkeypatch.setenv("REQTEST_STRATEGY", "traceable")
    tool = ReqTestTool()
    client = Client()
    tool.client = client
    output = tmp_path / "test_api.py"
    tool.generate_test("List items", str(output), str(tmp_path), "missing.json", "reset.sh")
    assert client.calls == 2
    assert "def test_items" in output.read_text(encoding="utf-8")


def test_contract_linter_uses_the_same_retrieved_paths_as_generation():
    import json

    context = json.dumps({"servers": ["http://runtime.test"], "operations": [
        {"method": "POST", "path": "/runtime/items", "requestBody": {
            "required": True, "content": {"application/json": {"type": "object"}}}},
    ]})
    requirement = ReqTestTool._lint_requirement("Create an item", context, "{}")
    assert '"/runtime/items"' in requirement
    assert '"/cached/items"' not in requirement


def test_contract_lint_context_preserves_security_of_candidate_operations():
    import json

    context = json.dumps({"servers": [], "operations": [
        {"method": "POST", "path": "/private/users/", "summary": "Create User"},
        {"method": "POST", "path": "/users/", "summary": "Create User",
         "authenticationRequired": True, "security": [{"BearerAuth": []}]},
    ]})
    requirement = ReqTestTool._lint_requirement("Create a superuser-authenticated user", context, "{}")
    embedded = requirement.split("Swagger/OpenAPI):\n", 1)[1]
    spec = json.loads(embedded)
    assert spec["paths"]["/users/"]["post"]["security"] == [{"BearerAuth": []}]
    assert spec["paths"]["/users/"]["post"]["summary"] == "Create User"


def test_contract_lint_context_preserves_update_parameters_and_error_responses():
    import json

    context = json.dumps({"servers": [], "operations": [{
        "method": "PUT", "path": "/todos/{id}", "summary": "Update todo",
        "parameters": [{"name": "id", "in": "path", "required": True}],
        "requestBody": {"required": True, "content": {"application/json": {
            "type": "object", "properties": {"id": {"type": "integer"}}}}},
        "successResponses": {"200": {"description": "Updated"}},
        "errorResponses": {"400": {"description": "ID mismatch"}},
    }]})
    requirement = ReqTestTool._lint_requirement("Update todo", context, "{}")
    spec = json.loads(requirement.split("Swagger/OpenAPI):\n", 1)[1])
    operation = spec["paths"]["/todos/{id}"]["put"]
    assert operation["parameters"][0]["name"] == "id"
    assert operation["responses"]["400"]["description"] == "ID mismatch"


def test_contract_strategy_repairs_privileged_operation_mismatch(tmp_path, monkeypatch):
    import json

    class Client:
        def __init__(self):
            self.prompts = []
            self.spent_usd = 0.0

        def generate(self, prompt, temperature=0.0):
            self.prompts.append(prompt)
            if len(self.prompts) == 1:
                path = "/api/v1/private/users/"
            else:
                path = "/api/v1/users/"
            return ("BASE_URL = 'http://127.0.0.1:8000'\n"
                    "def test_create_duplicate_user():\n"
                    "    login_url = f\"{BASE_URL}/api/v1/login/access-token\"\n"
                    "    login = requests.post(login_url, data={'username':'admin','password':'secret'}, timeout=20)\n"
                    "    headers = {'Authorization': 'Bearer ' + login.json()['access_token']}\n"
                    f"    create_url = f'{{BASE_URL}}{path}'\n"
                    "    response = requests.post(create_url, json={'email':'x@example.com','password':'p'}, headers=headers, timeout=20)\n"
                    "    assert response.status_code == 400\n", {"usage": {}})

    spec = {
        "openapi": "3.0.0", "servers": [{"url": "http://127.0.0.1:8000"}],
        "paths": {
            "/api/v1/login/access-token": {"post": {"summary": "Login Access Token"}},
            "/api/v1/private/users/": {"post": {"summary": "Create User", "operationId": "private-create_user"}},
            "/api/v1/users/": {"post": {"summary": "Create User", "operationId": "users-create_user",
                                                  "security": [{"BearerAuth": []}]}},
        },
    }
    spec_path = tmp_path / "openapi.json"
    spec_path.write_text(json.dumps(spec), encoding="utf-8")
    monkeypatch.setenv("REQTEST_STRATEGY", "contract")
    monkeypatch.setenv("REQTEST_USE_RUNTIME_OPENAPI", "0")
    tool = ReqTestTool()
    client = Client()
    tool.client = client
    output = tmp_path / "test_api.py"
    requirement = "Authenticate as the superuser, obtain an access token, and create a user with it."
    tool.generate_test(requirement, str(output), str(tmp_path), str(spec_path), "reset.sh",
                       "http://localhost:8000")

    source = output.read_text(encoding="utf-8")
    assert len(client.prompts) == 2
    assert "/api/v1/users/" in client.prompts[1]
    assert "/api/v1/login/access-token" in source
    assert "create_url = f'{BASE_URL}/api/v1/users/'" in source
    audit = json.loads(output.with_suffix(".contract.json").read_text(encoding="utf-8"))
    assert any("unprotected operation" in item for item in audit["initial_findings"])
    assert audit["remaining_findings"] == []


def test_contract_generation_repairs_uuid_value_over_openapi_max_length(tmp_path, monkeypatch):
    import json

    invalid = '''import uuid
import requests
BASE_URL = "http://127.0.0.1:5277"
def test_create_category():
    category_name = f"cat-{uuid.uuid4()}"
    response = requests.post(f"{BASE_URL}/categories", json={"name": category_name}, timeout=20)
    assert response.status_code == 200
'''
    repaired = invalid.replace('f"cat-{uuid.uuid4()}"', '"cat-123"')

    class Client:
        def __init__(self):
            self.prompts = []
            self.spent_usd = 0.0

        def generate(self, prompt, temperature=0.0):
            self.prompts.append(prompt)
            return (invalid if len(self.prompts) == 1 else repaired), {"usage": {}}

    spec = {
        "openapi": "3.0.0", "servers": [{"url": "http://127.0.0.1:5277"}],
        "paths": {"/categories": {"post": {
            "requestBody": {"content": {"application/json": {"schema": {
                "type": "object", "properties": {"name": {"type": "string", "maxLength": 30}}
            }}}}
        }}}
    }
    spec_path = tmp_path / "openapi.json"
    spec_path.write_text(json.dumps(spec), encoding="utf-8")
    monkeypatch.setenv("REQTEST_STRATEGY", "contract")
    monkeypatch.setenv("REQTEST_USE_RUNTIME_OPENAPI", "0")
    client = Client()
    tool = ReqTestTool()
    tool.client = client
    output = tmp_path / "test_api.py"
    tool.generate_test("Create a category with a unique name of at most 30 characters.",
                       str(output), str(tmp_path), str(spec_path), "reset.sh",
                       "http://127.0.0.1:5277")

    assert len(client.prompts) == 2
    assert "at least 40 characters" in client.prompts[1]
    assert "maxLength 30" in client.prompts[1]
    assert '"cat-123"' in output.read_text(encoding="utf-8")
    audit = json.loads(output.with_suffix(".contract.json").read_text(encoding="utf-8"))
    assert audit["repair_attempts"] == 1
    assert len(audit["initial_findings"]) == 1
    assert audit["remaining_findings"] == []
