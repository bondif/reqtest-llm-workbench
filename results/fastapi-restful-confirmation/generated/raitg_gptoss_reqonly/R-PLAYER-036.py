from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.delete("/players/")
assert response.status_code == 405


from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.delete("/players/123")
assert response.status_code == 204


from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.delete("/players/?foo=bar")
assert response.status_code == 405
