import json
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {"title": "  Sample Task  "}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
assert response.json()["title"] == "Sample Task"

import json
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {}
response = client.post("/tasks/", json=payload)
assert response.status_code == 422
errors = response.json().get("detail", [])
assert any("title" in (e.get("msg") or "") for e in errors)

import json
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {"title": "   "}
response = client.post("/tasks/", json=payload)
assert response.status_code == 422
errors = response.json().get("detail", [])
assert any("title" in (e.get("msg") or "") for e in errors)
