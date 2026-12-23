from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.get("/openapi.json")
assert r.status_code == 200
schema = r.json()
assert schema["openapi"] == "3.0.2"
assert schema["info"]["title"] == "python-samples-fastapi-restful"
assert "paths" in schema

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.post("/openapi.json")
assert r.status_code == 405
assert r.json()["detail"] == "Method Not Allowed"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.get("/openapi.json")
assert r.status_code == 200
schema = r.json()
paths = schema["paths"]
assert "/players/" in paths
player_get = paths["/players/"]["get"]
assert player_get["operationId"] == "get_all_async"
assert player_get["responses"]["200"]["description"] == "OK"
