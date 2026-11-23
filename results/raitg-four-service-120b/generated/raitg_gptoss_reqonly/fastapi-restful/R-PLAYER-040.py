from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"name": "Alice", "age": 30, "nickname": "Ally"}
resp = client.post("/players/", json=payload)
assert resp.status_code == 200
json_body = resp.json()
assert json_body["name"] == "Alice"
assert json_body["nickname"] == "Ally"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"age": 22}
resp = client.post("/players/", json=payload)
assert resp.status_code == 422
detail = resp.json().get('detail', [])
assert any('name' in err.get('loc', []) for err in detail)

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"name": "Bob", "age": 27}
resp = client.post("/players/", json=payload)
assert resp.status_code == 200
json_body = resp.json()
assert json_body["name"] == "Bob"
assert 'nickname' not in json_body
