from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {'firstName':'John','lastName':'Doe','squadNumber':1,'position':'Forward'}
r = client.post('/players/', json=payload)
assert r.status_code == 201
r = client.delete('/players/squadnumber/1')
assert r.status_code == 204
r = client.get('/players/squadnumber/1')
assert r.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.delete('/players/squadnumber/9999999999')
assert r.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {'firstName':'Max','lastName':'Boundary','squadNumber':2147483647,'position':'Midfielder'}
r = client.post('/players/', json=payload)
assert r.status_code == 201
r = client.delete('/players/squadnumber/2147483647')
assert r.status_code == 204
r = client.get('/players/squadnumber/2147483647')
assert r.status_code == 404
