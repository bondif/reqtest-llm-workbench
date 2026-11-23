from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# create completed task
resp1 = client.post('/tasks', json={'title': 'pos-completed', 'completed': True})
assert resp1.status_code == 201
task1 = resp1.json()
# create incomplete task
resp2 = client.post('/tasks', json={'title': 'pos-incomplete', 'completed': False})
assert resp2.status_code == 201
task2 = resp2.json()
# fetch completed tasks
r = client.get('/tasks?completed=true')
assert r.status_code == 200
data = r.json()
assert isinstance(data, list)
assert len(data) == 1
assert data[0]['id'] == task1['id']
assert data[0]['title'] == 'pos-completed'
assert data[0]['completed'] is True

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

r = client.get('/tasks?completed=maybe')
assert r.status_code == 422
json_resp = r.json()
assert 'detail' in json_resp
detail = json_resp['detail']
assert isinstance(detail, list)
assert any('value is not a valid boolean' in str(item) for item in detail)

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# create only incomplete task
resp = client.post('/tasks', json={'title': 'bnd-incomplete', 'completed': False})
assert resp.status_code == 201
task = resp.json()
# fetch completed=true -> expect empty list
r1 = client.get('/tasks?completed=true')
assert r1.status_code == 200
assert r1.json() == []
# fetch completed=false -> expect list with our task
r2 = client.get('/tasks?completed=false')
assert r2.status_code == 200
data = r2.json()
assert isinstance(data, list)
assert len(data) >= 1
found = any(item['id'] == task['id'] for item in data)
assert found is True
