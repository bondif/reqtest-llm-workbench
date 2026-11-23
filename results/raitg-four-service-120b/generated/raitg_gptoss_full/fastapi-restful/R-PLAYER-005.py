from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"firstName":"John","middleName":None,"lastName":"Doe","dateOfBirth":"1990-01-01","squadNumber":42,"position":"Forward","abbrPosition":"FWD","team":"TeamA","league":"LeagueA","starting11":True}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
resp2 = client.get(f"/players/squadnumber/{payload['squadNumber']}")
assert resp2.status_code == 200
data = resp2.json()
assert data["squadNumber"] == payload["squadNumber"]
assert data["firstName"] == payload["firstName"]
assert data["lastName"] == payload["lastName"]
assert data["position"] == payload["position"]
assert data["abbrPosition"] == payload["abbrPosition"]
assert data["team"] == payload["team"]
assert data["league"] == payload["league"]
assert data["starting11"] == payload["starting11"]

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.get("/players/squadnumber/9999")
assert resp.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.get("/players/squadnumber/-1")
assert resp.status_code == 404
