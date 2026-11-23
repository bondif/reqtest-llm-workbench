from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create player A
resp_a = client.post('/players', json={"name": "Alice", "squadNumber": 10})
assert resp_a.status_code == 201
id_a = resp_a.json()["id"]
# create player B
resp_b = client.post('/players', json={"name": "Bob", "squadNumber": 20})
assert resp_b.status_code == 201
id_b = resp_b.json()["id"]
# update A to a non‑conflicting squadNumber
resp_put = client.put(f'/players/{id_a}', json={"name": "Alice", "squadNumber": 30})
assert resp_put.status_code == 200
payload = resp_put.json()
assert payload["id"] == id_a
assert payload["squadNumber"] == 30

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create player A
resp_a = client.post('/players', json={"name": "Charlie", "squadNumber": 5})
assert resp_a.status_code == 201
id_a = resp_a.json()["id"]
# create player B
resp_b = client.post('/players', json={"name": "Dana", "squadNumber": 7})
assert resp_b.status_code == 201
id_b = resp_b.json()["id"]
# attempt conflicting update
resp_put = client.put(f'/players/{id_a}', json={"name": "Charlie", "squadNumber": 7})
assert resp_put.status_code == 409
err = resp_put.json()
assert err.get("detail") == "Squad number conflict"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create player X with minimum squadNumber
resp_x = client.post('/players', json={"name": "Eve", "squadNumber": 1})
assert resp_x.status_code == 201
id_x = resp_x.json()["id"]
# create player Y with a different squadNumber
resp_y = client.post('/players', json={"name": "Frank", "squadNumber": 2})
assert resp_y.status_code == 201
id_y = resp_y.json()["id"]
# attempt to set Y's squadNumber to the boundary value that collides
resp_put = client.put(f'/players/{id_y}', json={"name": "Frank", "squadNumber": 1})
assert resp_put.status_code == 409
err = resp_put.json()
assert err.get("detail") == "Squad number conflict"
