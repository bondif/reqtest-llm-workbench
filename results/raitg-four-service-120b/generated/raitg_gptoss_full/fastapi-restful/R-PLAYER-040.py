from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

payload = {
    "firstName": "John",
    "lastName": "Doe",
    "squadNumber": 101,
    "position": "Forward"
}
response = client.post("/players/", json=payload)
assert response.status_code == 201
data = response.json()
assert isinstance(data, dict)
assert "id" in data and isinstance(data["id"], str)
assert data["firstName"] == "John"
assert data["lastName"] == "Doe"
assert data["middleName"] is None
assert data["squadNumber"] == 101
assert data["position"] == "Forward"
assert data["abbrPosition"] is None
assert data["team"] is None
assert data["league"] is None
assert data["starting11"] is None
assert response.headers["Location"] == f"/players/squadnumber/{data['squadNumber']}"

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

payload = {
    "lastName": "Doe",
    "squadNumber": 102,
    "position": "Midfielder"
}
response = client.post("/players/", json=payload)
assert response.status_code == 422
# The validation error detail is a JSON list; ensure it mentions 'firstName'
error_detail = response.json()
assert isinstance(error_detail, dict)
assert "detail" in error_detail
# The detail list contains dicts with 'loc' and 'msg'
assert any('firstName' in str(item.get('loc', [])) for item in error_detail["detail"])

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

payload = {
    "firstName": "Alice",
    "lastName": "Smith",
    "squadNumber": 103,
    "position": "Defender"
}
# First creation should succeed
resp1 = client.post("/players/", json=payload)
assert resp1.status_code == 201
# Second creation with same squadNumber should conflict
resp2 = client.post("/players/", json=payload)
assert resp2.status_code == 409
conflict_body = resp2.json()
assert isinstance(conflict_body, dict)
assert conflict_body.get("detail") == "A Player with this squad number already exists."
