import httpx
from app import app

client = httpx.Client(app=app, base_url="http://test")
response = client.post("/tasks/", json={"title": "Test Task"})
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
data = response.json()
assert "id" in data, "Response missing 'id'"
assert data["title"] == "Test Task", f"Expected title 'Test Task', got {data['title']}"

import httpx
from app import app

client = httpx.Client(app=app, base_url="http://test")
response = client.post("/tasks/", json={})
assert response.status_code == 422, f"Expected 422, got {response.status_code}"

import httpx
from app import app

client = httpx.Client(app=app, base_url="http://test")
response = client.post("/tasks/", json={"title": ""})
assert response.status_code == 422, f"Expected 422, got {response.status_code}"
