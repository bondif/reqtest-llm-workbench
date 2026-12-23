from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {"firstName":"John","lastName":"Doe","squadNumber":9999,"position":"Midfielder"}
r = client.post("/players/", json=payload)
assert r.status_code == 201
# cleanup
cleanup_resp = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert cleanup_resp.status_code == 204

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {"firstName":"Jane","lastName":"Doe","squadNumber":-5,"position":"Forward"}
r = client.post("/players/", json=payload)
assert r.status_code == 422

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {"firstName":"Bob","lastName":"Smith","squadNumber":0,"position":"Defender"}
r = client.post("/players/", json=payload)
assert r.status_code == 422
