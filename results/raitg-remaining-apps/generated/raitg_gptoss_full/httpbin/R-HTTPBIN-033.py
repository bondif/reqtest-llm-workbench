from httpbin.core import app
client = app.test_client()
client.set_cookie('localhost', 'testcookie', 'value', domain='localhost')
r = client.get('/cookies')
assert r.status_code == 200
cookies = r.get_json()['cookies']
assert cookies['testcookie'] == 'value'

from httpbin.core import app
client = app.test_client()
client.set_cookie('localhost', 'badcookie', 'badvalue', domain='example.com')
r = client.get('/cookies')
assert r.status_code == 200
cookies = r.get_json()['cookies']
assert 'badcookie' not in cookies

from httpbin.core import app
client = app.test_client()
client.set_cookie('localhost', 'boundarycookie', 'boundary', domain='.localhost')
r = client.get('/cookies')
assert r.status_code == 200
cookies = r.get_json()['cookies']
assert cookies['boundarycookie'] == 'boundary'
