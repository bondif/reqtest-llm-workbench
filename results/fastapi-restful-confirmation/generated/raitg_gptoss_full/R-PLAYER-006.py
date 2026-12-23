from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {'firstName': 'John', 'middleName': 'A', 'lastName': 'Doe', 'dateOfBirth': '1990-01-01', 'squadNumber': 12345, 'position': 'Forward', 'abbrPosition': 'FW', 'team': 'TeamA', 'league': 'LeagueA', 'starting11': True}
r = client.post('/players/', json=payload)
assert r.status_code == 201
assert r.headers['Location'] == '/players/squadnumber/' + str(payload['squadNumber'])
data = r.json()
assert data['id'] is not None
assert data['firstName'] == payload['firstName']
assert data['squadNumber'] == payload['squadNumber']

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {'firstName': 'Jane', 'middleName': None, 'lastName': 'Smith', 'dateOfBirth': '1992-02-02', 'squadNumber': 9999, 'position': 'Midfielder', 'abbrPosition': 'MF', 'team': 'TeamB', 'league': 'LeagueB', 'starting11': False}
r1 = client.post('/players/', json=payload)
assert r1.status_code == 201
r2 = client.post('/players/', json=payload)
assert r2.status_code == 409
assert r2.json()['detail'] == 'A Player with this squad number already exists.'

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {'firstName': 'Boundary', 'middleName': None, 'lastName': 'Case', 'dateOfBirth': '2000-01-01', 'squadNumber': 0, 'position': 'Defender', 'abbrPosition': 'DF', 'team': 'TeamC', 'league': 'LeagueC', 'starting11': True}
r = client.post('/players/', json=payload)
assert r.status_code == 201
assert r.headers['Location'] == '/players/squadnumber/' + str(payload['squadNumber'])
data = r.json()
assert data['squadNumber'] == 0
