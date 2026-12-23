from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {
    'firstName':'John',
    'lastName':'Doe',
    'squadNumber':1001,
    'position':'Forward'
}
r = client.post('/players/', json=payload)
assert r.status_code == 201
data = r.json()
assert data['squadNumber'] == 1001
assert data['firstName'] == 'John'
assert data['lastName'] == 'Doe'
assert data['position'] == 'Forward'
assert data['middleName'] is None
assert data['dateOfBirth'] is None
assert data['abbrPosition'] is None
assert data['team'] is None
assert data['league'] is None
assert data['starting11'] is None
# cleanup
client.delete('/players/squadnumber/' + str(data['squadNumber']))
assert client.delete('/players/squadnumber/' + str(data['squadNumber'])).status_code == 204

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {
    'firstName':'Jane',
    'squadNumber':1002,
    'position':'Midfielder'
}
r = client.post('/players/', json=payload)
assert r.status_code == 422
detail = r.json()['detail']
assert detail[0]['msg'] == 'field required'
assert detail[0]['loc'] == ['body', 'lastName']

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {
    'firstName':'Alice',
    'lastName':'Brown',
    'squadNumber':1003,
    'position':'Defender',
    'nickname':''
}
r = client.post('/players/', json=payload)
assert r.status_code == 201
data = r.json()
assert data['squadNumber'] == 1003
assert 'nickname' not in data
# cleanup
client.delete('/players/squadnumber/' + str(data['squadNumber']))
assert client.delete('/players/squadnumber/' + str(data['squadNumber'])).status_code == 204
