from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {"name":"John Doe","age":25}
response = client.put("/players/1", json=payload)
assert 200 <= response.status_code < 300

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
response = client.put("/players/1")
assert response.status_code == 422

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {"name":"John Doe"}
response = client.put("/players/1", json=payload)
assert 200 <= response.status_code < 300
