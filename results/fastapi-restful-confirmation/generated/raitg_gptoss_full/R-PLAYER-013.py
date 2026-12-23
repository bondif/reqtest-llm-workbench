from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

# Create player A
payload_a = {"firstName":"John","lastName":"Doe","dateOfBirth":"1990-01-01","squadNumber":10,"position":"Forward","abbrPosition":"FW","team":"TeamA","league":"LeagueA","starting11":True}
r = client.post('/players/', json=payload_a)
assert r.status_code == 201
# Create player B
payload_b = {"firstName":"Jane","lastName":"Smith","dateOfBirth":"1992-02-02","squadNumber":20,"position":"Midfielder","abbrPosition":"MF","team":"TeamB","league":"LeagueB","starting11":False}
r = client.post('/players/', json=payload_b)
assert r.status_code == 201

# Update player A to new squad number 30
payload_a_update = payload_a.copy()
payload_a_update['squadNumber'] = 30
r = client.put('/players/squadnumber/10', json=payload_a_update)
assert r.status_code == 204

# Verify update
r = client.get('/players/squadnumber/30')
assert r.status_code == 200
assert r.json()['squadNumber'] == 30

# Cleanup
client.delete('/players/squadnumber/30')
client.delete('/players/squadnumber/20')

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

# Create player A
payload_a = {"firstName":"John","lastName":"Doe","dateOfBirth":"1990-01-01","squadNumber":10,"position":"Forward","abbrPosition":"FW","team":"TeamA","league":"LeagueA","starting11":True}
r = client.post('/players/', json=payload_a)
assert r.status_code == 201
# Create player B
payload_b = {"firstName":"Jane","lastName":"Smith","dateOfBirth":"1992-02-02","squadNumber":20,"position":"Midfielder","abbrPosition":"MF","team":"TeamB","league":"LeagueB","starting11":False}
r = client.post('/players/', json=payload_b)
assert r.status_code == 201

# Attempt to update player A to squadNumber 20 (conflict)
payload_a_conflict = payload_a.copy()
payload_a_conflict['squadNumber'] = 20
r = client.put('/players/squadnumber/10', json=payload_a_conflict)
assert r.status_code == 409

# Cleanup
client.delete('/players/squadnumber/10')
client.delete('/players/squadnumber/20')

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

# Create player A with max int-1
payload_a = {"firstName":"Max","lastName":"One","dateOfBirth":"1990-01-01","squadNumber":2147483646,"position":"Forward","abbrPosition":"FW","team":"TeamA","league":"LeagueA","starting11":True}
r = client.post('/players/', json=payload_a)
assert r.status_code == 201
# Create player B with max int
payload_b = {"firstName":"Max","lastName":"Two","dateOfBirth":"1992-02-02","squadNumber":2147483647,"position":"Midfielder","abbrPosition":"MF","team":"TeamB","league":"LeagueB","starting11":False}
r = client.post('/players/', json=payload_b)
assert r.status_code == 201

# Attempt to update player A to squadNumber 2147483647 (conflict)
payload_a_conflict = payload_a.copy()
payload_a_conflict['squadNumber'] = 2147483647
r = client.put('/players/squadnumber/2147483646', json=payload_a_conflict)
assert r.status_code == 409

# Cleanup
client.delete('/players/squadnumber/2147483646')
client.delete('/players/squadnumber/2147483647')
