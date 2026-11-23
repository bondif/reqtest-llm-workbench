from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
desc = "a" * 500
payload = {"title": "Positive Test", "description": desc}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["description"] == desc
assert isinstance(data.get("id"), int)


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
desc = "b" * 1500
payload = {"title": "Negative Test", "description": desc}
response = client.post("/tasks/", json=payload)
assert response.status_code == 422
assert "description" in response.text


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
desc = "c" * 1000
payload = {"title": "Boundary Test", "description": desc}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
assert response.json()["description"] == desc
