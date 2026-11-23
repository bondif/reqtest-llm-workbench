from main import app
from fastapi.testclient import TestClient
import re
client = TestClient(app)
payload = {
    "firstName": "John",
    "middleName": "A",
    "lastName": "Doe",
    "dateOfBirth": "1990-01-01",
    "squadNumber": 12345,
    "position": "Forward",
    "abbrPosition": "FWD",
    "team": "TeamX",
    "league": "LeagueY",
    "starting11": True,
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
data = resp.json()
assert isinstance(data.get("id"), str)
assert re.fullmatch(r"[0-9a-fA-F-]{36}", data["id"])  # UUID format
assert data["firstName"] == payload["firstName"]
assert resp.headers["Location"] == f"/players/squadnumber/{payload['squadNumber']}"

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {
    "firstName": "",
    "lastName": "Doe",
    "squadNumber": 12346,
    "position": "Midfielder",
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 422
detail = resp.json().get("detail")
assert isinstance(detail, list)
assert any("firstName" in err.get("loc", []) for err in detail), "firstName validation error not reported"

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {
    "firstName": "A",
    "lastName": "B",
    "squadNumber": 12347,
    "position": "Goalkeeper",
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
assert resp.json()["firstName"] == "A"
