from httpbin.core import app
client = app.test_client()

def test_known_route_returns_200_not_404():
    r = client.get('/get')
    assert r.status_code == 200
    assert r.status_code != 404
from httpbin.core import app
client = app.test_client()

def test_unknown_route_returns_404():
    r = client.get('/this-route-does-not-exist')
    assert r.status_code == 404
    assert r.status_code != 200
    assert r.status_code != 200
from httpbin.core import app
client = app.test_client()

def test_near_miss_route_prefix_returns_404():
    r_short = client.get('/ge')
    assert r_short.status_code == 404
    assert r_short.status_code != 200
    r_long = client.get('/gett')
    assert r_long.status_code == 404
    assert r_long.status_code != 200
    r_exact = client.get('/get')
    assert r_exact.status_code == 200
    assert r_exact.status_code != 404
from httpbin.core import app
client = app.test_client()

def test_unknown_nested_path_returns_404():
    r_get = client.get('/nonexistent/nested/deep')
    assert r_get.status_code == 404
    assert r_get.status_code != 200
    r_post = client.post('/nonexistent/nested/deep')
    assert r_post.status_code == 404
    assert r_post.status_code != 200
    r_put = client.put('/nonexistent/nested/deep')
    assert r_put.status_code == 404
    assert r_put.status_code != 200
