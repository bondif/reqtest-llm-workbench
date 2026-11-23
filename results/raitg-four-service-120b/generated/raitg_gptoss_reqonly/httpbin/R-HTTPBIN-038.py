from httpbin.core import app
client = app.test_client()
resp = client.get('/')
assert resp.status_code == 200
assert resp.headers.get('Access-Control-Allow-Origin') == '*'


from httpbin.core import app
client = app.test_client()
resp = client.get('/nonexistent')
assert resp.status_code == 404
assert resp.headers.get('Access-Control-Allow-Origin') == '*'


from httpbin.core import app
client = app.test_client()
long_path = '/' + 'a'*200
resp = client.get(long_path)
assert resp.status_code == 404
assert resp.headers.get('Access-Control-Allow-Origin') == '*'
