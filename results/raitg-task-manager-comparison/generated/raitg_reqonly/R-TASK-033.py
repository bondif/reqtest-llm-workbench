from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

response = client.get("/tasks/")
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
assert response.json() == [], f"Expected empty list, got {response.json()}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

response = client.post("/tasks/")
assert 400 <= response.status_code < 500, f"Expected 4xx, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

response = client.get("/tasks/", params={"page": 1, "size": 10})
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
assert response.json() == [], f"Expected empty list, got {response.json()}"
