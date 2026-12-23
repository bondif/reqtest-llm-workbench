import httpx
from app import app

client = httpx.Client(app=app)
try:
    response = client.get("/openapi.json")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert "openapi" in data, "Missing 'openapi' key"
    assert data["openapi"].startswith("3."), f"OpenAPI version not 3.x: {data['openapi']}"
finally:
    client.close()

import httpx
from app import app

client = httpx.Client(app=app)
try:
    response = client.get("/openapi.json/invalid")
    assert response.status_code == 404, f"Expected 404, got {response.status_code}"
finally:
    client.close()

import httpx
from app import app

client = httpx.Client(app=app)
try:
    response = client.get("/openapi.json")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    required_keys = {"openapi", "info", "paths"}
    missing = required_keys - data.keys()
    assert not missing, f"Missing required keys: {missing}"
finally:
    client.close()
