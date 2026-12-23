from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get("/players/squadNumber/10")
assert response.status_code == 200

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get("/players/squadNumber/abc")
assert response.status_code == 422

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get("/players/squadNumber/1")
assert response.status_code == 200
