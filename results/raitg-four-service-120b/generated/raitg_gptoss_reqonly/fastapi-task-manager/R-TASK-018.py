from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
response = client.get("/")
assert response.status_code == 200
assert response.json() == {"message": "Welcome"}

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
response = client.post("/")
assert response.status_code == 405
assert response.json() == {"detail": "Method Not Allowed"}

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
response = client.get("/")
assert response.status_code == 200
msg = response.json().get("message")
assert isinstance(msg, str)
assert len(msg) == 7
assert msg == "Welcome"
