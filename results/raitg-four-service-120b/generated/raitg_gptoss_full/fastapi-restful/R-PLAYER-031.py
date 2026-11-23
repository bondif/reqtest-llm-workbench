from fastapi.testclient import TestClient
from main import app
import json
client = TestClient(app)

def _cleanup():
    resp = client.get('/players/')
    if resp.status_code == 200:
        for p in resp.json():
            client.delete(f"/players/squadnumber/{p['squadNumber']}")
_cleanup()

payload1 = {
    "firstName": "Alice",
    "lastName": "Anderson",
    "squadNumber": 11,
    "position": "Forward"
}
resp1 = client.post('/players/', json=payload1)
assert resp1.status_code == 201, f"POST 1 failed: {resp1.status_code}"
created1 = resp1.json()
payload2 = {
    "firstName": "Bob",
    "lastName": "Baker",
    "squadNumber": 22,
    "position": "Midfielder"
}
resp2 = client.post('/players/', json=payload2)
assert resp2.status_code == 201, f"POST 2 failed: {resp2.status_code}"
created2 = resp2.json()
resp_get = client.get('/players/')
assert resp_get.status_code == 200, f"GET failed: {resp_get.status_code}"
assert resp_get.headers.get('X-Cache') == 'MISS', "Cache header should be MISS on first retrieval"
players = resp_get.json()
assert isinstance(players, list) and len(players) == 2, "Expected exactly two players"
assert players[0]['squadNumber'] == payload1['squadNumber'], "First player not in insertion order"
assert players[1]['squadNumber'] == payload2['squadNumber'], "Second player not in insertion order"
# Cleanup created records
client.delete(f"/players/squadnumber/{payload1['squadNumber']}")
client.delete(f"/players/squadnumber/{payload2['squadNumber']}")

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.get('/players/invalid')
assert resp.status_code == 404, f"Expected 404 for invalid path, got {resp.status_code}"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

def _cleanup():
    resp = client.get('/players/')
    if resp.status_code == 200:
        for p in resp.json():
            client.delete(f"/players/squadnumber/{p['squadNumber']}")
_cleanup()

payload = {
    "firstName": "Charlie",
    "lastName": "Clark",
    "squadNumber": 33,
    "position": "Defender"
}
resp_post = client.post('/players/', json=payload)
assert resp_post.status_code == 201, f"POST failed: {resp_post.status_code}"
# First retrieval – should be a cache miss
resp1 = client.get('/players/')
assert resp1.status_code == 200, f"First GET failed: {resp1.status_code}"
assert resp1.headers.get('X-Cache') == 'MISS', "First GET should have X-Cache MISS"
players1 = resp1.json()
assert isinstance(players1, list) and len(players1) == 1, "Expected exactly one player on first GET"
assert players1[0]['squadNumber'] == payload['squadNumber'], "Returned player does not match created one"
# Second retrieval – should be a cache hit
resp2 = client.get('/players/')
assert resp2.status_code == 200, f"Second GET failed: {resp2.status_code}"
assert resp2.headers.get('X-Cache') == 'HIT', "Second GET should have X-Cache HIT"
players2 = resp2.json()
assert players2 == players1, "Cache hit returned different data"
# Cleanup
client.delete(f"/players/squadnumber/{payload['squadNumber']}")
