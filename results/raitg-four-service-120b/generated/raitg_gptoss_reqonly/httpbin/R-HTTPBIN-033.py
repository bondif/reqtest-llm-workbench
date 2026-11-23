from app import app
client = app.test_client()
client.set_cookie('localhost', 'good', 'yes', domain='localhost')
resp = client.get('/cookies')
assert resp.status_code == 200
data = resp.get_json()
assert data == {"cookies": {"good": "yes"}}

from app import app
client = app.test_client()
client.set_cookie('localhost', 'bad', 'no', domain='other.com')
resp = client.get('/cookies')
assert resp.status_code == 200
data = resp.get_json()
assert data == {"cookies": {}}

from app import app
client = app.test_client()
client.set_cookie('localhost', 'dot', 'maybe', domain='.localhost')
resp = client.get('/cookies')
assert resp.status_code == 200
data = resp.get_json()
assert data == {"cookies": {"dot": "maybe"}}
