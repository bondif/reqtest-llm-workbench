from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

payload = {'name':'John Doe','dateOfBirth':'1990-01-01'}
response = client.post('/players/', json=payload)
assert response.status_code == 201
assert response.json()['dateOfBirth'] == '1990-01-01'

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

payload = {'name':'Jane Doe','dateOfBirth':'01-01-1990'}
response = client.post('/players/', json=payload)
assert response.status_code == 422
assert 'detail' in response.json()

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

payload = {'name':'Boundary','dateOfBirth':'0001-01-01'}
response = client.post('/players/', json=payload)
assert response.status_code == 201
assert response.json()['dateOfBirth'] == '0001-01-01'
