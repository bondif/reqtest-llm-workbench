from main import app
from fastapi.testclient import TestClient
import uuid
client = TestClient(app)
uid = str(uuid.uuid4())
payload = {"playerId": uid, "name": "Alice"}
resp = client.post('/players/', json=payload)
assert resp.status_code == 201
assert resp.json().get('playerId') == uid

from main import app
from fastapi.testclient import TestClient
import uuid
client = TestClient(app)
uid = str(uuid.uuid4())
payload = {"playerId": uid, "name": "Bob"}
first = client.post('/players/', json=payload)
assert first.status_code == 201
second = client.post('/players/', json=payload)
assert second.status_code == 409

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {"playerId": 0, "name": "Zero"}
first = client.post('/players/', json=payload)
assert first.status_code == 201
second = client.post('/players/', json=payload)
assert second.status_code == 409
