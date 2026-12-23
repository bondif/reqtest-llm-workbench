from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

payload = {"firstName": "John", "lastName": "Doe"}
response = client.post("/players/", json=payload)
assert response.status_code == 201
assert response.json()["firstName"] == "John"

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

payload = {"firstName": "", "lastName": "Doe"}
response = client.post("/players/", json=payload)
assert response.status_code == 422

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

payload = {"firstName": "A", "lastName": "Doe"}
response = client.post("/players/", json=payload)
assert response.status_code == 201
assert response.json()["firstName"] == "A"
