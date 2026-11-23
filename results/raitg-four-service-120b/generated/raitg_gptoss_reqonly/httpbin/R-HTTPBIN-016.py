from httpbin.core import app
from unittest.mock import patch

client = app.test_client()
with patch('random.choice', lambda seq: seq[1]):  # select second code (301)
    resp = client.get('/status/200,301,404')
assert resp.status_code == 301
assert resp.data == b''

from httpbin.core import app

client = app.test_client()
resp = client.get('/status/abc,200')
assert resp.status_code == 400
assert b'Bad Request' in resp.data or b'Invalid status code' in resp.data

from httpbin.core import app

client = app.test_client()
resp = client.get('/status/204')
assert resp.status_code == 204
assert resp.data == b''
