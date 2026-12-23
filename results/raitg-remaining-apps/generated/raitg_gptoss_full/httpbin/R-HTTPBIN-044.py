from httpbin.core import app
client = app.test_client()
# Action: send request
r = client.get('/cookies/set/%61%62%63/%31%32%33', follow_redirects=True)
# Expected: status 200 and cookie set
assert r.status_code == 200
json_data = r.get_json()
assert json_data['cookies']['abc'] == '123'

from httpbin.core import app
client = app.test_client()
# Action: send request with invalid percent-encoding
r = client.get('/cookies/set/%ZZ/val', follow_redirects=True)
# Expected: client error 400
assert r.status_code == 400

from httpbin.core import app
client = app.test_client()
# Action: send request with boundary value
r = client.get('/cookies/set/%FF/%FF', follow_redirects=True)
# Expected: status 200 and cookie set to \u00ff
assert r.status_code == 200
json_data = r.get_json()
assert json_data['cookies']['\u00ff'] == '\u00ff'
