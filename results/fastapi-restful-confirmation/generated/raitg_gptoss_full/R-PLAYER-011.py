from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Precondition: create player
create_resp = client.post("/players", json={"id":9999,"name":"John Doe"})
assert create_resp.status_code in (200,201)

# Action: PUT with matching ID
payload = {"id":9999,"name":"John Doe"}
response = client.put("/players/9999", json=payload)
assert response.status_code == 200

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Precondition: create player
create_resp = client.post("/players", json={"id":9999,"name":"John Doe"})
assert create_resp.status_code in (200,201)

# Action: PUT with mismatched ID
payload = {"id":10000,"name":"John Doe"}
response = client.put("/players/9999", json=payload)
assert response.status_code == 400

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Precondition: create player
create_resp = client.post("/players", json={"id":9999,"name":"John Doe"})
assert create_resp.status_code in (200,201)

# Action: PUT with body ID containing trailing space
payload = {"id":"9999 ","name":"John Doe"}
response = client.put("/players/9999", json=payload)
assert response.status_code == 400
