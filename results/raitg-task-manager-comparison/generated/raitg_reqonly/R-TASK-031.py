from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
unicode_title = "\u4efb\u52a1\u6807\u9898 \u2013 \ud83d\ude80"
payload = {"title": unicode_title, "description": "Test task"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["title"] == unicode_title

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {"title": None, "description": "Test"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 400

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
unicode_title = "a"
payload = {"title": unicode_title, "description": "Boundary test"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["title"] == unicode_title
