from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {"name":"Alice","squadNumber":10}
response = client.post("/players/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
# create initial player
payload1 = {"name":"Bob","squadNumber":20}
resp1 = client.post("/players/", json=payload1)
assert resp1.status_code == 201, f"Setup failed, got {resp1.status_code}"
# attempt duplicate
payload2 = {"name":"Charlie","squadNumber":20}
resp2 = client.post("/players/", json=payload2)
assert resp2.status_code == 409, f"Expected 409, got {resp2.status_code}"

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
# create initial player with boundary squadNumber
payload1 = {"name":"Dave","squadNumber":1}
resp1 = client.post("/players/", json=payload1)
assert resp1.status_code == 201, f"Setup failed, got {resp1.status_code}"
# attempt duplicate
payload2 = {"name":"Eve","squadNumber":1}
resp2 = client.post("/players/", json=payload2)
assert resp2.status_code == 409, f"Expected 409, got {resp2.status_code}"
