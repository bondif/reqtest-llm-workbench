from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
# Payload with client-supplied id
payload = {"title": "Test Task", "description": "Test description", "id": 123}
response = client.post("/tasks/", json=payload)
assert response.status_code in (200, 201), f"Unexpected status code: {response.status_code}"
data = response.json()
assert "id" in data, "Response JSON missing 'id' field"
assert isinstance(data["id"], int), f"Returned id is not an integer: {data['id']}"
assert data["id"] != 123, f"Returned id should not match client-supplied id 123, got {data['id']}"

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
# Payload missing 'title'
payload = {"description": "Missing title"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 400, f"Expected 400 Bad Request, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
# Payload with id=0
payload = {"title": "Boundary Test", "description": "Testing id=0", "id": 0}
response = client.post("/tasks/", json=payload)
assert response.status_code in (200, 201), f"Unexpected status code: {response.status_code}"
data = response.json()
assert "id" in data, "Response JSON missing 'id' field"
assert isinstance(data["id"], int), f"Returned id is not an integer: {data['id']}"
assert data["id"] > 0, f"Returned id should be positive and not zero, got {data['id']}"
