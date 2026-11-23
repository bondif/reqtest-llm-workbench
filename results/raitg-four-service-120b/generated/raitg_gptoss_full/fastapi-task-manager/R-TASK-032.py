from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {
    "title": "Sample Task",
    "description": "a" * 100,
    "completed": False
}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["title"] == payload["title"]
assert data["description"] == payload["description"]
assert isinstance(data["id"], int)
assert isinstance(data["created_at"], str)

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {
    "title": "Overflow Task",
    "description": "b" * 501,
    "completed": False
}
response = client.post("/tasks/", json=payload)
assert response.status_code == 422
error = response.json()
# The validation error list contains dicts with 'msg' describing the limit breach
assert any('ensure this value has at most 500 characters' in str(item.get('msg', '')) for item in error.get('detail', []))


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {
    "title": "Boundary Task",
    "description": "c" * 500,
    "completed": False
}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert len(data["description"]) == 500
assert data["description"] == payload["description"]
