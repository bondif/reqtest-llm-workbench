from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies/set/foo%20bar/baz%2Bqux', follow_redirects=True)
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert payload.get('cookies') == {"foo bar": "baz+qux"}

from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies/set/%GG/invalid', follow_redirects=False)
assert resp.status_code == 400

from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies/set/%61/%62', follow_redirects=True)
assert resp.status_code == 200
payload = resp.get_json()
assert payload.get('cookies') == {"a": "b"}
