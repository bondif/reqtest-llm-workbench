from httpbin.core import app
client = app.test_client()

def test_redirect_to_301():
    r = client.get('/redirect-to?url=http://example.com&status_code=301', follow_redirects=False)
    assert r.status_code == 301
    assert r.headers['Location'] == 'http://example.com'
from httpbin.core import app
client = app.test_client()

def test_redirect_to_302():
    r = client.get('/redirect-to?url=http://example.com&status_code=302', follow_redirects=False)
    assert r.status_code == 302
    assert r.headers['Location'] == 'http://example.com'
from httpbin.core import app
client = app.test_client()

def test_redirect_to_303():
    r = client.get('/redirect-to?url=http://example.com&status_code=303', follow_redirects=False)
    assert r.status_code == 303
    assert r.headers['Location'] == 'http://example.com'
from httpbin.core import app
client = app.test_client()

def test_redirect_to_307():
    r = client.get('/redirect-to?url=http://example.com&status_code=307', follow_redirects=False)
    assert r.status_code == 307
    assert r.headers['Location'] == 'http://example.com'
from httpbin.core import app
client = app.test_client()

def test_redirect_to_308():
    r = client.get('/redirect-to?url=http://example.com&status_code=308', follow_redirects=False)
    assert r.status_code == 308
    assert r.headers['Location'] == 'http://example.com'
from httpbin.core import app
client = app.test_client()

def test_redirect_to_default_302_no_status_code_param():
    r = client.get('/redirect-to?url=http://example.com', follow_redirects=False)
    assert r.status_code == 302
    assert r.headers['Location'] == 'http://example.com'
from httpbin.core import app
client = app.test_client()

def test_redirect_to_boundary_300_accepted():
    r = client.get('/redirect-to?url=http://example.com&status_code=300', follow_redirects=False)
    assert r.status_code == 300
    assert r.headers['Location'] == 'http://example.com'
from httpbin.core import app
client = app.test_client()

def test_redirect_to_boundary_299_rejected():
    r = client.get('/redirect-to?url=http://example.com&status_code=299', follow_redirects=False)
    assert r.status_code == 302
    assert r.headers['Location'] == 'http://example.com'
from httpbin.core import app
client = app.test_client()

def test_redirect_to_boundary_399_accepted():
    r = client.get('/redirect-to?url=http://example.com&status_code=399', follow_redirects=False)
    assert r.status_code == 399
    assert r.headers['Location'] == 'http://example.com'
from httpbin.core import app
client = app.test_client()

def test_redirect_to_boundary_400_rejected():
    r = client.get('/redirect-to?url=http://example.com&status_code=400', follow_redirects=False)
    assert r.status_code == 302
    assert r.headers['Location'] == 'http://example.com'
from httpbin.core import app
client = app.test_client()

def test_redirect_to_boundary_401_rejected():
    r = client.get('/redirect-to?url=http://example.com&status_code=401', follow_redirects=False)
    assert r.status_code == 302
    assert r.headers['Location'] == 'http://example.com'
from httpbin.core import app
client = app.test_client()

def test_redirect_to_location_header_exact_url():
    target = 'https://target.example.org/path?q=1'
    r = client.get('/redirect-to?url=' + target + '&status_code=307', follow_redirects=False)
    assert r.status_code == 307
    assert r.headers['Location'] == target
from httpbin.core import app
client = app.test_client()

def test_redirect_to_status_code_200_rejected():
    r = client.get('/redirect-to?url=http://example.com&status_code=200', follow_redirects=False)
    assert r.status_code == 302
    assert r.status_code != 200
    assert r.headers['Location'] == 'http://example.com'
from httpbin.core import app
client = app.test_client()

def test_redirect_to_status_code_500_rejected():
    r = client.get('/redirect-to?url=http://example.com&status_code=500', follow_redirects=False)
    assert r.status_code == 302
    assert r.status_code != 500
    assert r.headers['Location'] == 'http://example.com'
from httpbin.core import app
client = app.test_client()

def test_redirect_to_all_valid_codes_exact():
    for code in [301, 302, 303, 307, 308]:
        r = client.get('/redirect-to?url=http://example.com&status_code=' + str(code), follow_redirects=False)
        assert r.status_code == code, f'Expected {code}, got {r.status_code}'
        assert r.headers['Location'] == 'http://example.com'
from httpbin.core import app
client = app.test_client()

def test_redirect_to_status_code_not_mutated_to_neighbour():
    r301 = client.get('/redirect-to?url=http://a.com&status_code=301', follow_redirects=False)
    assert r301.status_code == 301
    assert r301.status_code != 302
    r307 = client.get('/redirect-to?url=http://a.com&status_code=307', follow_redirects=False)
    assert r307.status_code == 307
    assert r307.status_code != 308
    r308 = client.get('/redirect-to?url=http://a.com&status_code=308', follow_redirects=False)
    assert r308.status_code == 308
    assert r308.status_code != 307
