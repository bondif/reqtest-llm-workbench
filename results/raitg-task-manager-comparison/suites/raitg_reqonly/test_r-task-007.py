from fastapi.testclient import TestClient
from app import app as target_app
client = TestClient(target_app)
response = client.get("/tasks/", params={"limit": 10})
assert response.status_code == 200

from fastapi.testclient import TestClient
from app import app as target_app
client = TestClient(target_app)
response = client.get("/tasks/", params={"limit": 101})
assert response.status_code == 422

from fastapi.testclient import TestClient
from app import app as target_app
client = TestClient(target_app)
response = client.get("/tasks/", params={"limit": 100})
assert response.status_code == 200
