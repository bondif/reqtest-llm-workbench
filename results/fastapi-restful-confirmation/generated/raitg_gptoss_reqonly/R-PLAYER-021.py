from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)

player_name = f'test_{uuid.uuid4().hex[:8]}'
payload = {'name': player_name, 'team': 'TestTeam'}
r = client.post('/players', json=payload)
assert r.status_code == 201
player_id = r.json()['id']

r_del = client.delete(f'/players/{player_id}')
assert r_del.status_code == 200
assert r_del.json() == {'detail':'Player deleted'}

r_get = client.get(f'/players/{player_id}')
assert r_get.status_code == 404

from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

non_existent_id = 999999
r = client.delete(f'/players/{non_existent_id}')
assert r.status_code == 404
assert r.json() == {'detail':'Player not found'}

from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)

player_name = f'test_{uuid.uuid4().hex[:8]}'
payload = {'name': player_name, 'team': 'TestTeam'}
r = client.post('/players', json=payload)
assert r.status_code == 201
player_id = r.json()['id']

r1 = client.delete(f'/players/{player_id}')
assert r1.status_code == 200
assert r1.json() == {'detail':'Player deleted'}

r2 = client.delete(f'/players/{player_id}')
assert r2.status_code == 404
assert r2.json() == {'detail':'Player not found'}
