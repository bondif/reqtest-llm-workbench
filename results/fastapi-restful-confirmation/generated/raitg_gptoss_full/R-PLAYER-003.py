from fastapi.testclient import TestClient
from main import app
import uuid

client = TestClient(app)

# create player
squad_number = uuid.uuid4().int & 0xFFFFFFFF
payload = {
    'firstName': 'Test',
    'lastName': 'Player',
    'squadNumber': squad_number,
    'position': 'Midfielder'
}
r = client.post('/players/', json=payload)
assert r.status_code == 201
created = r.json()
assert 'id' in created
player_id = created['id']

# get by id
r2 = client.get(f'/players/{player_id}')
assert r2.status_code == 200
assert r2.json() == created

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

r = client.get('/players/invalid-uuid')
assert r.status_code == 422

from fastapi.testclient import TestClient
from main import app
import uuid

client = TestClient(app)

unknown_id = str(uuid.uuid4())
r = client.get(f'/players/{unknown_id}')
assert r.status_code == 404
assert r.json() == {'detail':'Not Found'}
