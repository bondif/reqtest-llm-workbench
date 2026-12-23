from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {"title": "  My Task  "}
response = client.post("/tasks/", json=payload)
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"
data = response.json()
assert data.get("title") == "My Task", f"Expected trimmed title 'My Task', got {data.get('title')}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {"title": "    "}
response = client.post("/tasks/", json=payload)
assert 400 <= response.status_code < 500, f"Expected 4xx, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {"title": " a "}
response = client.post("/tasks/", json=payload)
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"
data = response.json()
assert data.get("title") == "a", f"Expected trimmed title 'a', got {data.get('title')}"
