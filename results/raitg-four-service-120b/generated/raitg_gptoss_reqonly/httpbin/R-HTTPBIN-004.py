from app import app
client = app.test_client()
payload = {'field1': 'value1', 'field2': 'value2'}
r = client.post('/post', data=payload)
assert r.status_code == 200
body = r.get_json()
assert isinstance(body, dict)
assert body['url'].endswith('/post')
assert body['args'] == {}
assert body['form'] == payload
assert 'Content-Type' in body['headers']

from app import app
client = app.test_client()
malformed = '{invalid json'
r = client.post('/post', data=malformed, content_type='application/json')
assert r.status_code == 400
assert b'Bad Request' in r.data

from app import app
client = app.test_client()
r = client.post('/post')
assert r.status_code == 200
body = r.get_json()
assert isinstance(body, dict)
assert body['form'] == {}
assert body['args'] == {}
assert body['data'] == ''
