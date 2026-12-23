import httpx
from app import app
client = httpx.Client(app=app)
skip = 5
response = client.get("/tasks/", params={"skip": skip})
assert response.status_code == 200, f"Expected 200, got {response.status_code}"

import httpx
from app import app
client = httpx.Client(app=app)
skip = -1
response = client.get("/tasks/", params={"skip": skip})
assert response.status_code == 422, f"Expected 422, got {response.status_code}"

import httpx
from app import app
client = httpx.Client(app=app)
skip = 0
response = client.get("/tasks/", params={"skip": skip})
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
