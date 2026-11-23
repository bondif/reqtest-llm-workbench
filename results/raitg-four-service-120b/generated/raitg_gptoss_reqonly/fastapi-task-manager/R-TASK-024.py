from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
resp = client.get("/tasks")
assert resp.status_code == 200
assert resp.json() == []

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# payload lacks required 'title'
resp = client.post("/tasks", json={"description": "test"})
assert resp.status_code == 422
detail = resp.json().get("detail", [])
assert any("title" in err.get("loc", []) for err in detail)

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {"title": "A", "description": "B", "completed": False}
post_resp = client.post("/tasks", json=payload)
assert post_resp.status_code == 201
created = post_resp.json()
expected_keys = {"id", "title", "description", "completed"}
assert set(created.keys()) == expected_keys
get_resp = client.get("/tasks")
assert get_resp.status_code == 200
tasks = get_resp.json()
assert any(t["title"] == "A" for t in tasks)
for t in tasks:
    assert set(t.keys()) == expected_keys
