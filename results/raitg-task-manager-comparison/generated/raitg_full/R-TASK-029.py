from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
MAX_TITLE_LENGTH = 50
payload = {"title": "a" * (MAX_TITLE_LENGTH + 1)}
response = client.post("/tasks/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
MAX_TITLE_LENGTH = 50
payload = {"title": "a" * (MAX_TITLE_LENGTH - 10)}
response = client.post("/tasks/", json=payload)
assert response.status_code == 200, f"Expected 200, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
MAX_TITLE_LENGTH = 50
payload = {"title": "a" * MAX_TITLE_LENGTH}
response = client.post("/tasks/", json=payload)
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
