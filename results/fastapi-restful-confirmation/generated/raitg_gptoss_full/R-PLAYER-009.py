from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {'name':'John Doe','age':25,'team':'Eagles'}
response = client.post('/players/', json=payload)
assert response.status_code == 200, f'Expected 200, got {response.status_code}'

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {'age':25,'team':'Eagles'}
response = client.post('/players/', json=payload)
assert response.status_code == 422, f'Expected 422, got {response.status_code}'

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {'name':'John Doe','age':0,'team':'Eagles'}
response = client.post('/players/', json=payload)
assert response.status_code == 200, f'Expected 200, got {response.status_code}'
