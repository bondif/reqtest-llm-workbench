from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {"title": "Buy milk"}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
js = resp.json()
assert js["title"] == "Buy milk"
assert isinstance(js.get("id"), int)


from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {"title": 123}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 422
js = resp.json()
assert "detail" in js
assert isinstance(js["detail"], list)


from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {"title": ""}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
js = resp.json()
assert js["title"] == ""
assert isinstance(js.get("id"), int)
