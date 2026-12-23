from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {
    'first_name': 'John',
    'last_name': 'Doe',
    'squad_number': 10,
    'position': 'Forward'
}
response = client.post('/players/', json=payload)
assert response.status_code == 201
assert 'Location' in response.headers
data = response.json()
assert data['squad_number'] == 10
assert 'id' in data
assert len(data['id']) == 36

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {
    'first_name': 'Jane',
    'last_name': 'Smith',
    'position': 'Midfielder'
}
response = client.post('/players/', json=payload)
assert response.status_code == 422
detail = response.json()['detail']
assert any('squad_number' in d.get('loc', []) for d in detail)

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {
    'first_name': 'Alice',
    'last_name': 'Brown',
    'squad_number': '12',
    'position': 'Defender'
}
response = client.post('/players/', json=payload)
assert response.status_code == 422
detail = response.json()['detail']
assert any(d.get('type') == 'type_error.integer' for d in detail)
