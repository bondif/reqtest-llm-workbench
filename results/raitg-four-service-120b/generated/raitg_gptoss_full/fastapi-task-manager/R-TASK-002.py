from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {
    "title": "Write tests",
    "description": "Ensure coverage",
    "completed": false
}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
data = resp.json()
assert data["title"] == "Write tests"
assert data["description"] == "Ensure coverage"
assert data["completed"] is False
assert isinstance(data["id"], int)
assert isinstance(data["created_at"], str)


from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {
    "description": "No title provided",
    "completed": false
}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 422
err = resp.json()
assert isinstance(err, dict)
assert "detail" in err
# each item in detail is a dict with a 'loc' list; one of them must contain 'title'
assert any(
    isinstance(item, dict) and 
    isinstance(item.get("loc"), list) and 
    "title" in item["loc"]
    for item in err["detail"]
)


from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
title = "a" * 100  # exactly max_length defined in schema
payload = {"title": title}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
assert resp.json()["title"] == title
