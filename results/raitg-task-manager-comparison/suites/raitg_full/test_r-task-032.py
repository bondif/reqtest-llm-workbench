import sys
from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
# Positive test: 500 characters
description = "a" * 500
response = client.post("/tasks/", json={"description": description})
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"

import sys
from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
# Negative test: 1001 characters
description = "a" * 1001
response = client.post("/tasks/", json={"description": description})
assert 400 <= response.status_code < 500, f"Expected 4xx, got {response.status_code}"

import sys
from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
# Boundary test: 1000 characters
description = "a" * 1000
response = client.post("/tasks/", json={"description": description})
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"
