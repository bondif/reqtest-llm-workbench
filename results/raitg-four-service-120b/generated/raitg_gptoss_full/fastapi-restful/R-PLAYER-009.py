from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {
    "firstName": "John",
    "middleName": "A",
    "lastName": "Doe",
    "dateOfBirth": "1990-01-01",
    "squadNumber": 99,
    "position": "Forward",
    "abbrPosition": "FWD",
    "team": "FC Test",
    "league": "Test League",
    "starting11": true
}
response = client.post("/players/", json=payload)
assert response.status_code == 201
data = response.json()
assert isinstance(data, dict)
assert "id" in data
assert data["firstName"] == "John"
assert data["squadNumber"] == 99
assert response.headers["Location"] == f"/players/squadnumber/{data['squadNumber']}"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {
    "lastName": "Doe",
    "squadNumber": 100,
    "position": "Midfielder"
}
response = client.post("/players/", json=payload)
assert response.status_code == 422
json_body = response.json()
assert "detail" in json_body
assert any(err.get("loc", [])[-1] == "firstName" for err in json_body["detail"])

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {
    "firstName": "Jane",
    "lastName": "Smith",
    "squadNumber": "ten",
    "position": "Goalkeeper"
}
response = client.post("/players/", json=payload)
assert response.status_code == 422
json_body = response.json()
assert "detail" in json_body
assert any(err.get("loc", [])[-1] == "squadNumber" for err in json_body["detail"])
