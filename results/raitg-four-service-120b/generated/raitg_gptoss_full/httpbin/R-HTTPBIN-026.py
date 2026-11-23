from httpbin.core import app
client = app.test_client()

def test_redirect_to_valid_status():
    r = client.get('/redirect-to?url=http://example.com&status_code=301')
    assert r.status_code == 301
    assert r.headers['Location'] == 'http://example.com'

from httpbin.core import app
client = app.test_client()

def test_redirect_to_invalid_status():
    r = client.get('/redirect-to?url=http://example.com&status_code=200')
    assert r.status_code == 400

from httpbin.core import app
client = app.test_client()

def test_redirect_to_boundary_status():
    r_low = client.get('/redirect-to?url=http://example.com&status_code=299')
    assert r_low.status_code == 400
    r_lower = client.get('/redirect-to?url=http://example.com&status_code=300')
    assert r_lower.status_code == 300
    r_upper = client.get('/redirect-to?url=http://example.com&status_code=399')
    assert r_upper.status_code == 399
    r_high = client.get('/redirect-to?url=http://example.com&status_code=400')
    assert r_high.status_code == 400
