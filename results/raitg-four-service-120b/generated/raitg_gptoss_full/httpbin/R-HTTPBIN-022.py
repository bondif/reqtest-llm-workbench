from app import app as flask_app
flask_app.config['TESTING'] = True
client = flask_app.test_client()
r = client.get('/redirect/1')
assert r.status_code == 302
assert r.headers['Location'].endswith('/get')

from app import app as flask_app
flask_app.config['TESTING'] = True
client = flask_app.test_client()
r = client.get('/redirect/1?absolute=true')
assert r.status_code == 302
loc = r.headers['Location']
assert loc.startswith('http://') or loc.startswith('https://')
assert loc.rstrip('/').endswith('/get')

from app import app as flask_app
flask_app.config['TESTING'] = True
client = flask_app.test_client()
r = client.get('/redirect/0')
assert r.status_code == 500
assert 'Location' not in r.headers
