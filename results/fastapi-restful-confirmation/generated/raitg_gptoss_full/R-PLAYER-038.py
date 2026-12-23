from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

payload_create = {'firstName': 'John', 'lastName': 'Doe', 'squadNumber': 1001, 'position': 'Forward', 'middleName': 'A', 'dateOfBirth': '1990-01-01', 'abbrPosition': 'FW', 'team': 'TeamA', 'league': 'LeagueA', 'starting11': True}
r = client.post('/players/', json=payload_create)
assert r.status_code == 201

payload_update = {'firstName': 'Jane', 'lastName': 'Smith', 'squadNumber': 1001, 'position': 'Midfielder', 'middleName': 'B', 'dateOfBirth': '1992-02-02', 'abbrPosition': 'MF', 'team': 'TeamB', 'league': 'LeagueB', 'starting11': False}
r = client.put('/players/squadnumber/' + str(payload_update['squadNumber']), json=payload_update)
assert r.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

payload_create = {'firstName': 'Alice', 'lastName': 'Brown', 'squadNumber': 1002, 'position': 'Defender'}
r = client.post('/players/', json=payload_create)
assert r.status_code == 201

r = client.put('/players/squadnumber/' + str(payload_create['squadNumber']))
assert r.status_code == 422

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

payload_create = {'firstName': 'Bob', 'lastName': 'Green', 'squadNumber': 1003, 'position': 'Goalkeeper'}
r = client.post('/players/', json=payload_create)
assert r.status_code == 201

payload_update = {'firstName': 'Bob', 'lastName': 'Green', 'squadNumber': 1003, 'position': 'Goalkeeper'}
r = client.put('/players/squadnumber/' + str(payload_update['squadNumber']), json=payload_update)
assert r.status_code == 204
