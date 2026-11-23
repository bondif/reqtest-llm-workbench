from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

# create a player with minimal required fields
payload = {
    "firstName": "John",
    "lastName": "Doe",
    "squadNumber": 1001,
    "position": "Forward"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
player_id = resp.json()["id"]

# retrieve by id and verify name fields
resp2 = client.get(f"/players/{player_id}")
assert resp2.status_code == 200
data = resp2.json()
assert data["firstName"] == "John"
assert data["lastName"] == "Doe"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

# payload missing required firstName
payload = {
    "lastName": "Doe",
    "squadNumber": 1002,
    "position": "Midfielder"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 422
# ensure the validation error mentions firstName (camelCase)
errors = resp.json().get("detail", [])
assert any(
    isinstance(err, dict) and (
        "firstName" in err.get("loc", []) or 
        "first_name" in err.get("msg", "")
    )
    for err in errors
), "firstName validation error not reported"


from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

# minimal length names (1 character)
payload = {
    "firstName": "A",
    "lastName": "B",
    "squadNumber": 1003,
    "position": "Goalkeeper"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
pid = resp.json()["id"]
resp2 = client.get(f"/players/{pid}")
assert resp2.status_code == 200
data = resp2.json()
assert data["firstName"] == "A"
assert data["lastName"] == "B"
