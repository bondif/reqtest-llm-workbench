from app import app
from fastapi.testclient import TestClient
import re

client = TestClient(app)
payload = {"name":"John Doe","age":30}
response = client.post("/players/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
location = response.headers.get("Location")
assert location is not None, "Location header missing"
assert location.startswith("/players/"), f"Location header does not start with /players/: {location}"
id_part = location.split("/")[-1]
assert id_part.isdigit(), f"ID part is not numeric: {id_part}"

from app import app
from fastapi.testclient import TestClient

client = TestClient(app)
payload = {"age":30}
response = client.post("/players/", json=payload)
assert response.status_code == 400, f"Expected 400, got {response.status_code}"

from app import app
from fastapi.testclient import TestClient
import re

client = TestClient(app)
payload = {"name":"Jane Doe","age":25}
response = client.post("/players/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
location = response.headers.get("Location")
assert location is not None, "Location header missing"
id_part = location.split("/")[-1]
assert id_part.isdigit(), f"ID part is not numeric: {id_part}"
