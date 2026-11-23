from httpbin.core import app
client = app.test_client()
# Relative redirect positive scenario
r = client.get('/redirect/1', follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/get'
r2 = client.get('/redirect/1', follow_redirects=True)
assert r2.status_code == 200
json_data = r2.get_json()
assert isinstance(json_data, dict)
assert json_data['url'].endswith('/get')

from httpbin.core import app
client = app.test_client()
# Absolute redirect boundary scenario
r = client.get('/absolute-redirect/1', follow_redirects=False)
assert r.status_code == 302
loc = r.headers['Location']
assert loc.startswith('http://')
r2 = client.get('/absolute-redirect/1', follow_redirects=True)
assert r2.status_code == 200
json_data = r2.get_json()
assert isinstance(json_data, dict)
assert json_data['url'].endswith('/get')

from httpbin.core import app
client = app.test_client()
# Negative test for invalid redirect count
r = client.get('/redirect/-1', follow_redirects=False)
assert r.status_code == 404
