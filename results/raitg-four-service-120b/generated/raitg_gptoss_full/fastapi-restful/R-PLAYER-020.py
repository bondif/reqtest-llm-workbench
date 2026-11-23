from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create player
payload = {"firstName": "John", "lastName": "Doe", "squadNumber": 10, "position": "Forward"}
resp = client.post('/players/', json=payload)
assert resp.status_code == 201
assert resp.json()["squadNumber"] == 10
# update player
update_payload = {"firstName": "Jane", "lastName": "Doe", "squadNumber": 10, "position": "Midfielder"}
resp = client.put('/players/squadnumber/10', json=update_payload)
assert resp.status_code == 204
# verify persistence
resp = client.get('/players/squadnumber/10')
assert resp.status_code == 200
data = resp.json()
assert data["firstName"] == "Jane"
assert data["position"] == "Midfielder"
# cleanup
resp = client.delete('/players/squadnumber/10')
assert resp.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create player
payload = {"firstName": "Alice", "lastName": "Smith", "squadNumber": 20, "position": "Defender"}
resp = client.post('/players/', json=payload)
assert resp.status_code == 201
# mismatched update
bad_payload = {"firstName": "Alice", "lastName": "Smith", "squadNumber": 21, "position": "Defender"}
resp = client.put('/players/squadnumber/20', json=bad_payload)
assert resp.status_code == 400
# cleanup
resp = client.delete('/players/squadnumber/20')
assert resp.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# choose a high squadNumber unlikely to exist
sq = 9999
payload = {"firstName": "Ghost", "lastName": "Player", "squadNumber": sq, "position": "Goalkeeper"}
resp = client.put(f'/players/squadnumber/{sq}', json=payload)
assert resp.status_code == 404
