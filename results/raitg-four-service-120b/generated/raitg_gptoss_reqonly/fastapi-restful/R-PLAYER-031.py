from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# create three players
resp1 = client.post('/players/', json={"name": "Alice"})
assert resp1.status_code == 201
id1 = resp1.json()["id"]
resp2 = client.post('/players/', json={"name": "Bob"})
assert resp2.status_code == 201
id2 = resp2.json()["id"]
resp3 = client.post('/players/', json={"name": "Charlie"})
assert resp3.status_code == 201
id3 = resp3.json()["id"]

# retrieve list
r = client.get('/players/')
assert r.status_code == 200
players = r.json()
assert isinstance(players, list)
assert len(players) == 3
ids = [p["id"] for p in players]
# exact ordering check
assert ids == sorted([id1, id2, id3])
assert ids[0] < ids[1] < ids[2]

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

r = client.post('/players/')
assert r.status_code == 405

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

r = client.get('/players/')
assert r.status_code == 200
players = r.json()
assert isinstance(players, list)
assert len(players) == 0
