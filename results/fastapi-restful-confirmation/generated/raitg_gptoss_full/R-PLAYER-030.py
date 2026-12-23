from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {"firstName":"John","lastName":"Doe","squadNumber":10001,"position":"Forward"}
r = client.post("/players/", json=payload)
assert r.status_code == 201
player_id = r.json()["id"]

r_del = client.delete(f"/players/{player_id}")
assert r_del.status_code == 204

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

r_del = client.delete("/players/99999")
assert r_del.status_code == 404

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {"firstName":"Jane","lastName":"Smith","squadNumber":10002,"position":"Midfielder"}
r = client.post("/players/", json=payload)
assert r.status_code == 201
player_id = r.json()["id"]

r_del1 = client.delete(f"/players/{player_id}")
assert r_del1.status_code == 204

r_del2 = client.delete(f"/players/{player_id}")
assert r_del2.status_code == 404
