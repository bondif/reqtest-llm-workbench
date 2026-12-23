from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)
squad_number = 12345
payload = {'firstName':'John','middleName':'A','lastName':'Doe','dateOfBirth':'1990-01-01','squadNumber':squad_number,'position':'Forward','abbrPosition':'FW','team':'TeamA','league':'League1','starting11':True}
r = client.post('/players/', json=payload)
assert r.status_code == 201
player = r.json()
assert player['squadNumber'] == squad_number
player_id = player['id']
r2 = client.get(f'/players/{player_id}')
assert r2.status_code == 200
data = r2.json()
assert data['squadNumber'] == squad_number
assert data['id'] == player_id
client.delete(f'/players/squadnumber/{squad_number}')

from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)
nonexistent_id = str(uuid.uuid4())
r = client.get(f'/players/{nonexistent_id}')
assert r.status_code == 404
assert r.json() == {'detail':'Not Found'}

from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)
squad_number = 0
payload = {'firstName':'Boundary','middleName':None,'lastName':'Case','dateOfBirth':'2000-01-01','squadNumber':squad_number,'position':'Midfielder','abbrPosition':'MF','team':'TeamB','league':'League2','starting11':False}
r = client.post('/players/', json=payload)
assert r.status_code == 201
player = r.json()
assert player['squadNumber'] == squad_number
player_id = player['id']
r2 = client.get(f'/players/{player_id}')
assert r2.status_code == 200
data = r2.json()
assert data['squadNumber'] == squad_number
client.delete(f'/players/squadnumber/{squad_number}')
