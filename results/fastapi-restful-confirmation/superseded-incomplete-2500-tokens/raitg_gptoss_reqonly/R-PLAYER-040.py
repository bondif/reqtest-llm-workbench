from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {
    "name": "Alice Smith",
    "age": 28
}
response = client.post("/players/", json=payload)
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {
    "name": "Bob Johnson",
    "age": 35,
    "nickname": 12345
}
response = client.post("/players/", json=payload)
assert response.status_code >= 400, f"Expected 4xx, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {
    "name": "Charlie Davis",
    "age": 22,
    "nickname": "a" * 30
}
response = client.post("/players/", json=payload)
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"
