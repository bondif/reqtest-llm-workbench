from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
for i in range(60):
    payload = {"title": f"RateTestPos{i}", "description": "positive test", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    resp = r.json()
    assert resp["title"] == payload["title"]
    assert resp["description"] == payload["description"]
    assert resp["completed"] == payload["completed"]

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
for i in range(61):
    payload = {"title": f"RateTestBVA{i}", "description": "boundary test", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    if i == 60:
        resp = r.json()
        assert resp["title"] == payload["title"]
        assert resp["description"] == payload["description"]
        assert resp["completed"] == payload["completed"]

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# Missing required 'title' field triggers FastAPI validation error
invalid_payload = {"description": "no title provided", "completed": False}
r = client.post("/tasks/", json=invalid_payload)
assert r.status_code == 422
# Request a task ID that is highly unlikely to exist
r2 = client.get("/tasks/999999")
assert r2.status_code == 404
