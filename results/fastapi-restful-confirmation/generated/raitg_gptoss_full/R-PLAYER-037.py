from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

payload = {
    'firstName': 'John',
    'lastName': 'Doe',
    'squadNumber': 10,
    'position': 'Forward'
}
r = client.post('/players/', json=payload)
assert r.status_code == 201
r = client.get('/players/squadnumber/10')
assert r.status_code == 200
data = r.json()
assert data['squadNumber'] == 10

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

r = client.get('/players/squadnumber/abc')
assert r.status_code == 422

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

payload = {
    'firstName': 'Alice',
    'lastName': 'Smith',
    'squadNumber': 1,
    'position': 'Midfielder'
}
r = client.post('/players/', json=payload)
assert r.status_code == 201
r = client.get('/players/squadnumber/001')
assert r.status_code == 200
data = r.json()
assert data['squadNumber'] == 1
