import httpx
from app import app

client = httpx.Client(app=app)
payload = {"name":"John Doe","age":25,"team":"Team A"}
response = client.post("/players/", json=payload)
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"

import httpx
from app import app

client = httpx.Client(app=app)
payload = {"age":25,"team":"Team A"}  # missing 'name'
response = client.post("/players/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"

import httpx
from app import app

client = httpx.Client(app=app)
payload = {"name":"A"*256,"age":25,"team":"Team A"}  # name too long
response = client.post("/players/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"
