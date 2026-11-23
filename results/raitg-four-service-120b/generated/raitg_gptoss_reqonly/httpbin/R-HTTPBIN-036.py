from httpbin.core import app
client = app.test_client()
resp = client.get('/get')
assert resp.status_code == 200
json_body = resp.get_json()
assert isinstance(json_body, dict)
assert 'url' in json_body


from httpbin.core import app
client = app.test_client()
resp = client.get('/this_path_does_not_exist')
assert resp.status_code == 404


from httpbin.core import app
client = app.test_client()
resp = client.get('/a')
assert resp.status_code == 404
