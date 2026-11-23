from httpbin.core import app
client = app.test_client()

def test_status_post_200():
    r = client.post('/status/200')
    assert r.status_code == 200
    assert r.data == b''


from httpbin.core import app
client = app.test_client()

def test_status_post_invalid_string():
    r = client.post('/status/abc')
    assert r.status_code == 400
    assert b'Invalid status code' in r.data


from httpbin.core import app
client = app.test_client()

def test_status_post_boundary_low():
    r = client.post('/status/99')
    assert r.status_code == 99
    assert r.data == b''
