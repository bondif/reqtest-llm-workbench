from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.get("/players")
assert r.status_code == 200
players = r.json()
assert isinstance(players, list) and len(players) > 0
squad = players[0]["squadNumber"]
r2 = client.get(f"/players/squadNumber/{squad}")
assert r2.status_code == 200
assert r2.json()["squadNumber"] == squad

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.get("/players")
assert r.status_code == 200
players = r.json()
assert isinstance(players, list) and len(players) > 0
max_squad = max(p["squadNumber"] for p in players)
unknown = max_squad + 1
r2 = client.get(f"/players/squadNumber/{unknown}")
assert r2.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.get("/players")
assert r.status_code == 200
players = r.json()
assert isinstance(players, list) and len(players) > 0
min_squad = min(p["squadNumber"] for p in players)
r2 = client.get(f"/players/squadNumber/{min_squad}")
assert r2.status_code == 200
assert r2.json()["squadNumber"] == min_squad
below = min_squad - 1
r3 = client.get(f"/players/squadNumber/{below}")
assert r3.status_code == 404
