from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

payload = {"squadNumber": 1}
response = client.post("/players/", json=payload)
assert response.status_code == 201
assert response.json()["squadNumber"] == 1

from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

payload = {"squadNumber": -1}
response = client.post("/players/", json=payload)
assert response.status_code == 422

detail = response.json()["detail"]
assert isinstance(detail, list)
assert detail[0]["msg"] == "value must be greater than 0"
assert detail[0]["loc"] == ["body", "squadNumber"]

from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

payload = {"squadNumber": 0}
response = client.post("/players/", json=payload)
assert response.status_code == 422

detail = response.json()["detail"]
assert isinstance(detail, list)
assert detail[0]["msg"] == "value must be greater than 0"
assert detail[0]["loc"] == ["body", "squadNumber"]
