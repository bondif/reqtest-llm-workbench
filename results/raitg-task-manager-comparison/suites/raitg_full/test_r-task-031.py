from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)
unicode_title = "任务标题😀"
payload = {"title": unicode_title, "description": "desc", "completed": False}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["title"] == unicode_title
assert data["description"] == "desc"
assert data["completed"] is False


from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)
long_title = "a" * 101
payload = {"title": long_title, "description": "desc", "completed": False}
response = client.post("/tasks/", json=payload)
assert response.status_code == 422


from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)
boundary_title = "😀" * 100
payload = {"title": boundary_title, "description": "desc", "completed": False}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["title"] == boundary_title
