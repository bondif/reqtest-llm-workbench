from httpbin.core import app
from http import HTTPStatus
client = app.test_client()
resp = client.get('/status/404')
assert resp.status_code == 404
assert resp.data.decode('utf-8') == HTTPStatus(404).phrase

from httpbin.core import app
client = app.test_client()
resp = client.get('/status/301')
assert resp.status_code == 301
assert resp.data.decode('utf-8') == ''

from httpbin.core import app
from http import HTTPStatus
client = app.test_client()
try:
    phrase_599 = HTTPStatus(599).phrase
except ValueError:
    phrase_599 = "Network Connect Timeout Error"
for code in (400, 599):
    resp = client.get(f'/status/{code}')
    assert resp.status_code == code
    if code == 599:
        assert resp.data.decode('utf-8') == phrase_599
    else:
        assert resp.data.decode('utf-8') == HTTPStatus(code).phrase
for code in (399, 600):
    resp = client.get(f'/status/{code}')
    assert resp.status_code == code
    assert resp.data.decode('utf-8') == ''
