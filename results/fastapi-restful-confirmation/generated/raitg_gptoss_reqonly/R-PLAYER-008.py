from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# Create player with squadNumber 1
payload = {"name":"Alice","squadNumber":1}
r = client.post("/players/", json=payload)
assert r.status_code == 201
data = r.json()
assert data["squadNumber"] == 1

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# Create initial player with squadNumber 10
payload = {"name":"Bob","squadNumber":10}
r1 = client.post("/players/", json=payload)
assert r1.status_code == 201
# Attempt duplicate
r2 = client.post("/players/", json=payload)
assert r2.status_code == 409
detail = r2.json()["detail"]
assert detail == "Player with squadNumber 10 already exists."

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# Create player with max squadNumber 9999
payload = {"name":"Charlie","squadNumber":9999}
r = client.post("/players/", json=payload)
assert r.status_code == 201
data = r.json()
assert data["squadNumber"] == 9999
