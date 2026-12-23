from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

r = client.get('/tasks/?skip=0')
assert r.status_code == 200
assert isinstance(r.json(), list)


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

r = client.get('/tasks/?skip=-1')
assert r.status_code == 422
body = r.json()
assert 'detail' in body
errors = body['detail']
assert isinstance(errors, list)
assert len(errors) >= 1


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

r_neg = client.get('/tasks/?skip=-1')
assert r_neg.status_code == 422

r_zero = client.get('/tasks/?skip=0')
assert r_zero.status_code == 200
assert isinstance(r_zero.json(), list)

r_one = client.get('/tasks/?skip=1')
assert r_one.status_code == 200
assert isinstance(r_one.json(), list)


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

r = client.get('/tasks/?skip=-100')
assert r.status_code == 422
body = r.json()
assert 'detail' in body
errors = body['detail']
assert isinstance(errors, list)
assert len(errors) >= 1
locs = [str(e.get('loc', '')) for e in errors]
assert any('skip' in loc for loc in locs)


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

r = client.get('/tasks/?skip=5')
assert r.status_code == 200
body = r.json()
assert isinstance(body, list)


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

r = client.get('/tasks/?skip=-1')
assert r.status_code == 422
body = r.json()
assert 'detail' in body
errors = body['detail']
assert len(errors) >= 1
skip_errors = [e for e in errors if 'skip' in str(e.get('loc', []))]
assert len(skip_errors) >= 1
first = skip_errors[0]
assert 'type' in first
assert first['type'] != ''
