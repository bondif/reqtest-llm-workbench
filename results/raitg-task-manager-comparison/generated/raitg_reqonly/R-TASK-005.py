from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get("/tasks/", params={"skip":5,"limit":10})
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
data = response.json()
assert isinstance(data, list), f"Expected list, got {type(data)}"
assert len(data) <= 10, f"Expected <=10 items, got {len(data)}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get("/tasks/", params={"skip":-1,"limit":10})
assert response.status_code == 400, f"Expected 400, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get("/tasks/", params={"limit":0})
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
data = response.json()
assert isinstance(data, list), f"Expected list, got {type(data)}"
assert len(data) == 0, f"Expected 0 items, got {len(data)}"
