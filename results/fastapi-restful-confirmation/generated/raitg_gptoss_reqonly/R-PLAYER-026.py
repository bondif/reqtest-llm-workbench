from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get("/players")
assert response.status_code == 200
assert response.headers["Content-Type"] == "application/json"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get("/players/9999")
assert response.status_code == 404
assert response.headers["Content-Type"] == "application/json"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get("/players/0")
assert response.status_code == 404
assert response.headers["Content-Type"] == "application/json"
