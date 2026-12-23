from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
response = client.get("/players/")
assert response.status_code == 200

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
response = client.delete("/players/")
assert response.status_code == 405

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
response = client.delete("/players")
assert response.status_code == 405
