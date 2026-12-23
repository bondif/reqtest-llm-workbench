from httpbin.core import app
client = app.test_client()
name = 'foo%20bar'
value = 'baz%21'
r = client.get(f'/cookies/set/{name}/{value}')
assert r.status_code == 200
data = r.get_json()
assert data == {'cookies': {'foo bar': 'baz!'}}

from httpbin.core import app
client = app.test_client()
name = 'foo%2Gbar'
value = 'baz'
r = client.get(f'/cookies/set/{name}/{value}')
assert r.status_code == 400

from httpbin.core import app
client = app.test_client()
name = '%25'
value = '%2F'
r = client.get(f'/cookies/set/{name}/{value}')
assert r.status_code == 200
data = r.get_json()
assert data == {'cookies': {'%': '/'}}
