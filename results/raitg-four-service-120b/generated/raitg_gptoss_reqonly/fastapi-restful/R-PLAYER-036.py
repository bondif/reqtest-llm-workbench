from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get("/players/")
assert response.status_code == 200
assert isinstance(response.json(), list)

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.delete("/players/")
assert response.status_code == 405
allow = response.headers.get("allow", "")
assert "DELETE" not in allow

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.delete("/players")
assert response.status_code == 405
allow = response.headers.get("allow", "")
assert "DELETE" not in allow
