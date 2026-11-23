from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {"title": "任务🚀", "description": "Unicode test", "completed": false}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["title"] == payload["title"]
assert data["description"] == payload["description"]
assert data["completed"] is False
assert isinstance(data["id"], int)
assert isinstance(data["created_at"], str)

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {"title": "", "description": "Empty title", "completed": false}
response = client.post("/tasks/", json=payload)
assert response.status_code == 422
err = response.json()
assert any("title" in e.get("loc", []) for e in err.get("detail", []))

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
title_100 = "😀" * 100
payload = {"title": title_100, "description": "max length", "completed": false}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
data = resp.json()
assert data["title"] == title_100
assert len(data["title"]) == 100
title_101 = "😀" * 101
payload2 = {"title": title_101, "description": "exceeds", "completed": false}
resp2 = client.post("/tasks/", json=payload2)
assert resp2.status_code == 422
