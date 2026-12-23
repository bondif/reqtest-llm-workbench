from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
description = "a" * 500
response = client.post("/tasks/", json={"description": description})
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
description = "a" * 1001
response = client.post("/tasks/", json={"description": description})
assert 400 <= response.status_code < 500, f"Expected 4xx, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
description = "a" * 1000
response = client.post("/tasks/", json={"description": description})
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"
