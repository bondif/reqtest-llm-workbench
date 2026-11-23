from httpbin.core import app
client = app.test_client()
name = 'testname'
value = 'testvalue'
resp = client.get(f'/cookies/set/{name}/{value}')
assert resp.status_code == 302
assert resp.headers.get('Location', '').endswith('/cookies')
set_cookie_hdr = resp.headers.get('Set-Cookie')
assert set_cookie_hdr is not None
assert f'{name}={value}' in set_cookie_hdr
assert 'Secure' not in set_cookie_hdr
# follow the redirect
redir_resp = client.get(resp.headers['Location'])
assert redir_resp.status_code == 200
json_body = redir_resp.get_json()
assert isinstance(json_body, dict)
assert json_body.get('cookies', {}).get(name) == value

from httpbin.core import app
client = app.test_client()
# Missing value segment leads to no matching route
resp = client.get('/cookies/set/onlyname/')
assert resp.status_code == 404
# Ensure no Set-Cookie header is present
assert 'Set-Cookie' not in resp.headers

from httpbin.core import app
client = app.test_client()
name = 'bigvalue'
large_value = 'x' * 1024  # 1 KiB payload (boundary size)
resp = client.get(f'/cookies/set/{name}/{large_value}')
assert resp.status_code == 302
set_cookie_hdr = resp.headers.get('Set-Cookie')
assert set_cookie_hdr is not None
# The header may truncate long values; ensure the prefix is present
assert set_cookie_hdr.startswith(f'{name}=')
# Follow redirect to verify storage
redir_resp = client.get(resp.headers['Location'])
assert redir_resp.status_code == 200
json_body = redir_resp.get_json()
assert json_body.get('cookies', {}).get(name) == large_value
