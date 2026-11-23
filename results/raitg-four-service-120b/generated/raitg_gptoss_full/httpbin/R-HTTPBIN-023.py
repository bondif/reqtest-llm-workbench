from httpbin.core import app
client = app.test_client()

def test_redirect_positive():
    r = client.get('/redirect/1')
    assert r.status_code == 302
    # Flask may return an absolute URL; we only require the path component.
    loc = r.headers.get('Location', '')
    assert loc.endswith('/get')


from httpbin.core import app
client = app.test_client()

def test_redirect_zero():
    r = client.get('/redirect/0')
    assert r.status_code == 400


from httpbin.core import app
client = app.test_client()

def test_redirect_negative():
    r = client.get('/redirect/-1')
    assert r.status_code == 400
