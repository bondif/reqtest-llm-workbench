from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Clean up any existing player with squad number 10
client.delete('/players/squadnumber/10')

payload = {
    "firstName": "Lionel",
    "middleName": None,
    "lastName": "Messi",
    "dateOfBirth": "1987-06-24",
    "squadNumber": 10,
    "position": "Forward",
    "abbrPosition": "FW",
    "team": "PSG",
    "league": "Ligue1",
    "starting11": True
}

r = client.post('/players/', json=payload)
assert r.status_code == 201
assert r.headers['Location'] == '/players/squadnumber/10'
created = r.json()
assert created['squadNumber'] == 10
assert created['firstName'] == "Lionel"
assert created['lastName'] == "Messi"
assert created['team'] == "PSG"

# Retrieve
r = client.get('/players/squadnumber/10')
assert r.status_code == 200
retrieved = r.json()
assert retrieved == created

# Delete
r = client.delete('/players/squadnumber/10')
assert r.status_code == 204

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Ensure no player with squad number 9999
client.delete('/players/squadnumber/9999')

r = client.get('/players/squadnumber/9999')
assert r.status_code == 404

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Clean up any existing player with squad number 1
client.delete('/players/squadnumber/1')

payload = {
    "firstName": "Cristiano",
    "middleName": None,
    "lastName": "Ronaldo",
    "dateOfBirth": "1985-02-05",
    "squadNumber": 1,
    "position": "Forward",
    "abbrPosition": "FW",
    "team": "Manchester United",
    "league": "PremierLeague",
    "starting11": True
}

r = client.post('/players/', json=payload)
assert r.status_code == 201
assert r.headers['Location'] == '/players/squadnumber/1'
created = r.json()
assert created['squadNumber'] == 1
assert created['firstName'] == "Cristiano"

r = client.get('/players/squadnumber/1')
assert r.status_code == 200
retrieved = r.json()
assert retrieved == created

r = client.delete('/players/squadnumber/1')
assert r.status_code == 204
