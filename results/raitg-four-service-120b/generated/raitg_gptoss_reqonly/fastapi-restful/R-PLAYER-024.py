from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {"name": "Alice", "dateOfBirth": "1990-05-20", "team": "Eagles"}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
json_body = resp.json()
assert json_body.get("dateOfBirth") == "1990-05-20"

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {"name": "Bob", "dateOfBirth": "20-05-1990", "team": "Falcons"}
resp = client.post("/players/", json=payload)
assert resp.status_code == 422
json_body = resp.json()
assert any('dateOfBirth' in str(item) for item in json_body.get('detail', []))

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {"name": "Carol", "dateOfBirth": "2020-02-29", "team": "Lions"}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
json_body = resp.json()
assert json_body.get("dateOfBirth") == "2020-02-29"
