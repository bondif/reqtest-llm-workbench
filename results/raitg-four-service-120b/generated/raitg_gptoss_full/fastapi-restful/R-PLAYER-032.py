from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {"first_name": "Ada", "last_name": "Lovelace", "squad_number": 10, "position": "Midfielder"}
post_resp = client.post("/players/", json=payload)
assert post_resp.status_code == 201
player_id = post_resp.json()["id"]
get_resp = client.get(f"/players/{player_id}")
assert get_resp.status_code == 200
assert get_resp.json()["squadNumber"] == 10

from main import app
from fastapi.testclient import TestClient
from uuid import uuid4
client = TestClient(app)
missing_id = str(uuid4())
resp = client.get(f"/players/{missing_id}")
assert resp.status_code == 404
# FastAPI returns a JSON body with a "detail" key; ensure squadNumber is absent
assert "squadNumber" not in resp.text

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
# lower boundary
payload_low = {"first_name": "Low", "last_name": "Boundary", "squad_number": 0, "position": "Goalkeeper"}
resp_low = client.post("/players/", json=payload_low)
assert resp_low.status_code == 201
id_low = resp_low.json()["id"]
get_low = client.get(f"/players/{id_low}")
assert get_low.status_code == 200
assert get_low.json()["squadNumber"] == 0
# upper boundary (max 32‑bit signed int)
payload_high = {"first_name": "High", "last_name": "Boundary", "squad_number": 2147483647, "position": "Defender"}
resp_high = client.post("/players/", json=payload_high)
assert resp_high.status_code == 201
id_high = resp_high.json()["id"]
get_high = client.get(f"/players/{id_high}")
assert get_high.status_code == 200
assert get_high.json()["squadNumber"] == 2147483647
