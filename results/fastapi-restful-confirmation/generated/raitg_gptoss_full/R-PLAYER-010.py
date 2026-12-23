from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

# Create player
create_body = {
    'first_name': 'Alice',
    'middle_name': None,
    'last_name': 'Smith',
    'date_of_birth': '1990-01-01',
    'squad_number': 1001,
    'position': 'Forward',
    'abbr_position': 'FW',
    'team': 'TeamA',
    'league': 'League1',
    'starting11': True
}
r = client.post('/players/', json=create_body)
assert r.status_code == 201
created = r.json()
player_id = created['id']

# Update player
update_body = {
    'first_name': 'AliceUpdated',
    'middle_name': None,
    'last_name': 'Smith',
    'date_of_birth': '1990-01-01',
    'squad_number': 1001,
    'position': 'Midfielder',
    'abbr_position': 'MF',
    'team': 'TeamB',
    'league': 'League2',
    'starting11': False
}
r = client.put(f'/players/squadnumber/1001', json=update_body)
assert r.status_code == 204
assert r.content == b''

# Retrieve updated
r = client.get(f'/players/squadnumber/1001')
assert r.status_code == 200
updated = r.json()
assert updated['id'] == player_id
assert updated['first_name'] == 'AliceUpdated'
assert updated['position'] == 'Midfielder'
assert updated['abbr_position'] == 'MF'
assert updated['team'] == 'TeamB'
assert updated['league'] == 'League2'
assert updated['starting11'] == False

# Clean up
r = client.delete(f'/players/squadnumber/1001')
assert r.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

# Create player
create_body = {
    'first_name': 'Bob',
    'middle_name': None,
    'last_name': 'Brown',
    'date_of_birth': '1985-05-05',
    'squad_number': 1002,
    'position': 'Defender',
    'abbr_position': 'DF',
    'team': 'TeamC',
    'league': 'League3',
    'starting11': True
}
r = client.post('/players/', json=create_body)
assert r.status_code == 201
created = r.json()
player_id = created['id']

# Attempt update with mismatched squad number
update_body = {
    'first_name': 'BobUpdated',
    'middle_name': None,
    'last_name': 'Brown',
    'date_of_birth': '1985-05-05',
    'squad_number': 9999,
    'position': 'Defender',
    'abbr_position': 'DF',
    'team': 'TeamC',
    'league': 'League3',
    'starting11': True
}
r = client.put(f'/players/squadnumber/1002', json=update_body)
assert r.status_code == 400

# Clean up
r = client.delete(f'/players/squadnumber/1002')
assert r.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

# Attempt update on non-existent player
update_body = {
    'first_name': 'Charlie',
    'middle_name': None,
    'last_name': 'Davis',
    'date_of_birth': '1992-02-02',
    'squad_number': 1003,
    'position': 'Goalkeeper',
    'abbr_position': 'GK',
    'team': 'TeamD',
    'league': 'League4',
    'starting11': False
}
r = client.put(f'/players/squadnumber/1003', json=update_body)
assert r.status_code == 404
