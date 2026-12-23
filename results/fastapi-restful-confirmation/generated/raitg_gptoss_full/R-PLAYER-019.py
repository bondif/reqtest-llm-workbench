from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {
    'firstName': 'John',
    'middleName': 'A',
    'lastName': 'Doe',
    'dateOfBirth': '1990-01-01',
    'squadNumber': 10,
    'position': 'Forward',
    'abbrPosition': 'FW',
    'team': 'TeamA',
    'league': 'League1',
    'starting11': True
}
r = client.post('/players/', json=payload)
assert r.status_code == 201
data = r.json()
assert data['squadNumber'] == 10
assert 'id' in data
assert r.headers['Location'] == '/players/squadnumber/10'
r2 = client.get(f'/players/squadnumber/{data['squadNumber']}')
assert r2.status_code == 200
assert r2.json() == data

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {
    'firstName': 'John',
    'middleName': 'A',
    'lastName': 'Doe',
    'dateOfBirth': '1990-01-01',
    'squadNumber': 10,
    'position': 'Forward',
    'abbrPosition': 'FW',
    'team': 'TeamA',
    'league': 'League1',
    'starting11': True
}
r = client.post('/players/', json=payload)
assert r.status_code == 409
assert r.json()['detail'] == 'A Player with this squad number already exists.'

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {
    'firstName': 'Boundary',
    'middleName': None,
    'lastName': 'Case',
    'dateOfBirth': '2000-01-01',
    'squadNumber': 0,
    'position': 'Midfielder',
    'abbrPosition': 'MF',
    'team': 'TeamB',
    'league': 'League2',
    'starting11': False
}
r = client.post('/players/', json=payload)
assert r.status_code == 201
data = r.json()
assert data['squadNumber'] == 0
r2 = client.get(f'/players/squadnumber/{data['squadNumber']}')
assert r2.status_code == 200
assert r2.json() == data
