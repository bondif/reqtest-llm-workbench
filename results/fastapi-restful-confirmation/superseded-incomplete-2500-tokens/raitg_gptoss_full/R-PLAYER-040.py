from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {"name": "John Doe", "age": 25}
response = client.post("/players/", json=payload)
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {"name": "Jane Doe", "age": 30, "nickname": 12345}
response = client.post("/players/", json=payload)
assert 400 <= response.status_code < 500, f"Expected 4xx, got {response.status_code}"

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
nickname = "a" * 50
payload = {"name": "Alice", "age": 22, "nickname": nickname}
response = client.post("/players/", json=payload)
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"
