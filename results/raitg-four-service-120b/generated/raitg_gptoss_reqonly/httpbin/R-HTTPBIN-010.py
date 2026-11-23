from httpbin.core import app
client = app.test_client()
resp = client.delete('/delete')
assert resp.status_code == 200
j = resp.get_json()
assert isinstance(j, dict)
assert j['url'].endswith('/delete')
assert j['args'] == {}
assert j['form'] == {}
assert j['files'] == {}
assert j['json'] is None
assert j['origin'] == '127.0.0.1'
assert isinstance(j['headers'], dict)
assert 'Host' in j['headers']

from httpbin.core import app
client = app.test_client()
resp = client.delete('/delete/doesnotexist')
assert resp.status_code == 404

from httpbin.core import app
client = app.test_client()
resp = client.delete('/delete?param=', json={"k": "v"})
assert resp.status_code == 200
j = resp.get_json()
assert isinstance(j, dict)
assert j['args'] == {"param": ""}
assert j['json'] == {"k": "v"}
assert j['origin'] == '127.0.0.1'
assert j['form'] == {}
assert j['files'] == {}
