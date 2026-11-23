from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get('/players/1')
assert response.status_code == 200
payload = response.json()
assert payload["id"] == 1
assert payload["position"] == "Forward"


from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get('/players/9999')
assert response.status_code == 404
payload = response.json()
assert "position" not in payload


from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get('/players/0')
assert response.status_code == 404
payload = response.json()
assert "position" not in payload
