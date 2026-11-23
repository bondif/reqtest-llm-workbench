from app import app
client = app.test_client()
r = client.post('/post', data={'foo': 'bar'})
assert r.status_code == 200
json_resp = r.get_json()
assert json_resp['method'] == 'POST'
assert json_resp['form'] == {'foo': 'bar'}

from app import app
client = app.test_client()
r = client.get('/post')
assert r.status_code == 405

from app import app
client = app.test_client()
r = client.head('/post')
assert r.status_code == 405
