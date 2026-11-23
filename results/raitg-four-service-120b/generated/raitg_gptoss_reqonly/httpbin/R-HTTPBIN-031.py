from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies/set?alpha=beta')
assert resp.status_code == 200
assert resp.get_json() == {"cookies": {"alpha": "beta"}}
assert 'alpha=beta' in resp.headers.get('Set-Cookie', '')


from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies/set')
assert resp.status_code == 400
# When error, httpbin returns JSON with "message"; ensure no "cookies" key
json_body = resp.get_json(silent=True) or {}
assert 'cookies' not in json_body


from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies/set?x=1&y=&z=longvalue1234567890')
assert resp.status_code == 200
expected = {"cookies": {"x": "1", "y": "", "z": "longvalue1234567890"}}
assert resp.get_json() == expected
set_cookie = resp.headers.get('Set-Cookie', '')
assert 'x=1' in set_cookie
assert 'y=' in set_cookie  # empty value
assert 'z=longvalue1234567890' in set_cookie
