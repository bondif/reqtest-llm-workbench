from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
payload = {
    "firstName": "John",
    "lastName": "Doe",
    "age": 30,
    "team": "Eagles"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
json_body = resp.json()
assert json_body.get("firstName") == "John"
assert isinstance(json_body.get("id"), int)


from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
payload = {
    "firstName": "",
    "lastName": "Doe",
    "age": 30,
    "team": "Eagles"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 422
json_body = resp.json()
# The FastAPI validation error includes a list under "detail"
assert any('firstName' in str(item) for item in json_body.get('detail', []))


from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
payload = {
    "firstName": "A",
    "lastName": "Doe",
    "age": 30,
    "team": "Eagles"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
json_body = resp.json()
assert json_body.get("firstName") == "A"
assert isinstance(json_body.get("id"), int)
