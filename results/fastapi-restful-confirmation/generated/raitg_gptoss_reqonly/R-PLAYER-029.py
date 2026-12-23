from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {'name':'John Doe','age':30,'position':'Forward'}
r = client.post('/players', json=payload)
assert r.status_code == 201
player = r.json()
player_id = player['id']
put_payload = payload
r1 = client.put('/players/' + str(player_id), json=put_payload)
assert r1.status_code == 200
resp1 = r1.json()
r2 = client.put('/players/' + str(player_id), json=put_payload)
assert r2.status_code == 200
resp2 = r2.json()
expected = {'id':player_id,'name':'John Doe','age':30,'position':'Forward'}
assert resp1 == expected
assert resp2 == expected

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {'name':'Jane Doe','age':25,'position':'Midfielder'}
r = client.post('/players', json=payload)
assert r.status_code == 201
player_id = r.json()['id']
put_payload = {'age':25,'position':'Midfielder'}
r_put = client.put('/players/' + str(player_id), json=put_payload)
assert r_put.status_code == 400
assert 'name' in r_put.json()['detail']

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {'name':'Baby Player','age':0,'position':'Goalkeeper'}
r = client.post('/players', json=payload)
assert r.status_code == 201
player_id = r.json()['id']
put_payload = payload
r1 = client.put('/players/' + str(player_id), json=put_payload)
assert r1.status_code == 200
resp1 = r1.json()
r2 = client.put('/players/' + str(player_id), json=put_payload)
assert r2.status_code == 200
resp2 = r2.json()
expected = {'id':player_id,'name':'Baby Player','age':0,'position':'Goalkeeper'}
assert resp1 == expected
assert resp2 == expected
