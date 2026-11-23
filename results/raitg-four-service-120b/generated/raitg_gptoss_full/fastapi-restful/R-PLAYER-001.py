from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"firstName":"John","lastName":"Doe","squadNumber":9999,"position":"Forward"}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
resp = client.get("/players/")
assert resp.status_code == 200
data = resp.json()
assert isinstance(data, list)
assert any(p["squadNumber"] == 9999 for p in data)
assert resp.headers.get("X-Cache") == "MISS"
client.delete("/players/squadnumber/9999")

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"firstName":"Jane","lastName":"Smith","squadNumber":9998,"position":"Midfielder"}
client.post("/players/", json=payload)
client.get("/players/")
resp = client.get("/players/")
assert resp.status_code == 200
assert resp.headers.get("X-Cache") == "HIT"
client.delete("/players/squadnumber/9998")

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.get("/players/invalid")
assert resp.status_code == 404
