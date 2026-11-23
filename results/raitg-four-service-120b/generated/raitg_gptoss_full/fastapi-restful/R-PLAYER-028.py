from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.get('/players/')
assert resp.status_code == 200
assert resp.json() == []

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {
    "firstName": "John",
    "lastName": "Doe",
    "position": "Forward"
}
resp = client.post('/players/', json=payload)
assert resp.status_code == 422
assert 'squadNumber' in resp.text

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {
    "firstName": "Zero",
    "lastName": "Hero",
    "squadNumber": 0,
    "position": "Goalkeeper"
}
post_resp = client.post('/players/', json=payload)
assert post_resp.status_code == 201
post_data = post_resp.json()
assert post_data["squadNumber"] == 0
assert post_data["firstName"] == "Zero"
get_resp = client.get('/players/squadnumber/0')
assert get_resp.status_code == 200
assert get_resp.json()["squadNumber"] == 0
delete_resp = client.delete('/players/squadnumber/0')
assert delete_resp.status_code == 204
