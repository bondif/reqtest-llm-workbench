from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
squad_number = 1001
payload = {
    "firstName": "John",
    "lastName": "Doe",
    "squadNumber": squad_number,
    "position": "Forward"
}
r = client.post("/players/", json=payload)
assert r.status_code == 201
assert r.headers["Location"] == f"/players/squadnumber/{squad_number}"
resp = r.json()
assert resp["firstName"] == "John"
assert "id" in resp
# cleanup
del_resp = client.delete(f"/players/squadnumber/{squad_number}")
assert del_resp.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
squad_number = 1002
payload = {
    "firstName": "",
    "lastName": "Doe",
    "squadNumber": squad_number,
    "position": "Forward"
}
r = client.post("/players/", json=payload)
assert r.status_code == 422
assert "detail" in r.json()

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
squad_number = 1003
payload = {
    "firstName": "A",
    "lastName": "Doe",
    "squadNumber": squad_number,
    "position": "Forward"
}
r = client.post("/players/", json=payload)
assert r.status_code == 201
assert r.headers["Location"] == f"/players/squadnumber/{squad_number}"
resp = r.json()
assert resp["firstName"] == "A"
assert "id" in resp
# cleanup
del_resp = client.delete(f"/players/squadnumber/{squad_number}")
assert del_resp.status_code == 204
