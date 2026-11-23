from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies')
assert resp.status_code == 200
assert resp.get_json() == {"cookies": {}}

from httpbin.core import app
client = app.test_client()
resp = client.post('/cookies')
assert resp.status_code == 405

from httpbin.core import app
from httpbin.helpers import ENV_COOKIES
client = app.test_client()
# Set a normal cookie
client.get('/cookies/set/foo/bar')
# Choose an env cookie name (first in the list) and set it
env_name = ENV_COOKIES[0]
client.get(f'/cookies/set/{env_name}/secret')
# GET without show_env – env cookie should be hidden
resp_hidden = client.get('/cookies')
assert resp_hidden.status_code == 200
json_hidden = resp_hidden.get_json()['cookies']
assert json_hidden.get('foo') == 'bar'
assert env_name not in json_hidden
# GET with show_env=1 – env cookie should be visible
resp_shown = client.get('/cookies?show_env=1')
assert resp_shown.status_code == 200
json_shown = resp_shown.get_json()['cookies']
assert json_shown.get('foo') == 'bar'
assert json_shown.get(env_name) == 'secret'
