from httpbin.core import app
client = app.test_client()
url = 'https://example.com'
r = client.post('/redirect-to', json={'url': url})
assert r.status_code == 200
assert r.is_json
assert r.json['url'] == url

from httpbin.core import app
client = app.test_client()
r = client.post('/redirect-to', json={})
assert r.status_code == 400
assert r.is_json
assert 'url' in r.json.get('error', '') or 'URL' in r.json.get('error', '')

from httpbin.core import app
client = app.test_client()
url = 'a'
r = client.post('/redirect-to', json={'url': url})
assert r.status_code == 200
assert r.is_json
assert r.json['url'] == url
