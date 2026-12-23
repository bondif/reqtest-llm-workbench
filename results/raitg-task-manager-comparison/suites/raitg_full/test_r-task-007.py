from fastapi.testclient import TestClient
from app import app as target_app
client = TestClient(target_app)
limit = 10
response = client.get("/tasks/", params={"limit": limit})
assert response.status_code == 200

from fastapi.testclient import TestClient
from app import app as target_app
client = TestClient(target_app)
limit = 101
response = client.get("/tasks/", params={"limit": limit})
assert response.status_code == 422

from fastapi.testclient import TestClient
from app import app as target_app
client = TestClient(target_app)
limit = 100
response = client.get("/tasks/", params={"limit": limit})
assert response.status_code == 200
