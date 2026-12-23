from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {"name": "John Doe", "age": 30}
response = client.post("/players/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
location = response.headers.get("Location")
assert location is not None, "Location header missing"
assert location.startswith("/players/"), f"Location header does not start with /players/: {location}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {"age": 25}
response = client.post("/players/", json=payload)
assert 400 <= response.status_code < 500, f"Expected 4xx, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app
import re

client = TestClient(app)

payload = {"name": "Alice"}
response = client.post("/players/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
location = response.headers.get("Location")
assert location is not None, "Location header missing"
assert re.match(r"^/players/\d+$", location), f"Location header does not match pattern: {location}"
