from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# create first task
r1 = client.post('/tasks', json={"title": "t1", "description": "d1"})
assert r1.status_code == 201
id1 = r1.json()['id']
# create second task
r2 = client.post('/tasks', json={"title": "t2", "description": "d2"})
assert r2.status_code == 201
id2 = r2.json()['id']
# delete both tasks
del1 = client.delete(f'/tasks/{id1}')
assert del1.status_code == 200
del2 = client.delete(f'/tasks/{id2}')
assert del2.status_code == 200
# verify empty list
get_resp = client.get('/tasks')
assert get_resp.status_code == 200
assert get_resp.json() == []

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# ensure clean state
while True:
    resp = client.get('/tasks')
    assert resp.status_code == 200
    tasks = resp.json()
    if not tasks:
        break
    for t in tasks:
        client.delete(f"/tasks/{t['id']}")
# attempt invalid delete
bad = client.delete('/tasks/999999')
assert bad.status_code == 404
assert isinstance(bad.json().get('detail'), str)
# verify still empty
final = client.get('/tasks')
assert final.status_code == 200
assert final.json() == []

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# create a single task
r = client.post('/tasks', json={"title": "only", "description": "single"})
assert r.status_code == 201
tid = r.json()['id']
# delete the task
d = client.delete(f'/tasks/{tid}')
assert d.status_code == 200
# verify empty list
g = client.get('/tasks')
assert g.status_code == 200
assert g.json() == []
