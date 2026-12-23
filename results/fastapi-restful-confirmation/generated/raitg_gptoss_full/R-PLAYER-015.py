from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"firstName":"John","middleName":"A","lastName":"Doe","dateOfBirth":"1990-01-01","squadNumber":10,"position":"Forward","abbrPosition":"FW","team":"TeamA","league":"LeagueA","starting11":True}
r = client.post("/players/", json=payload)
assert r.status_code == 201
r = client.delete("/players/squadnumber/10")
assert r.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.delete("/players/squadnumber/999999")
assert r.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"firstName":"Zero","middleName":None,"lastName":"Player","dateOfBirth":"2000-01-01","squadNumber":0,"position":"Midfield","abbrPosition":"MF","team":"TeamZero","league":"LeagueZero","starting11":False}
r = client.post("/players/", json=payload)
assert r.status_code == 201
r = client.delete("/players/squadnumber/0")
assert r.status_code == 204
