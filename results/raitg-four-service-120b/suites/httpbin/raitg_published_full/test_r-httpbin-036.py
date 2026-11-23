from httpbin.core import app
client = app.test_client()

def test_unknown_path_returns_404():
    r = client.get('/this-path-does-not-exist')
    assert r.status_code == 404
from httpbin.core import app
client = app.test_client()

def test_known_route_get_returns_200_not_404():
    r = client.get('/get')
    assert r.status_code == 200
    assert r.status_code != 404
from httpbin.core import app
client = app.test_client()

def test_path_one_char_off_from_known_route_returns_404():
    r1 = client.get('/gets')
    assert r1.status_code == 404
    r2 = client.get('/ge')
    assert r2.status_code == 404
from httpbin.core import app
client = app.test_client()

def test_unknown_path_all_http_methods_return_404():
    r_get = client.get('/nonexistent-route')
    assert r_get.status_code == 404
    r_post = client.post('/nonexistent-route')
    assert r_post.status_code == 404
    r_put = client.put('/nonexistent-route')
    assert r_put.status_code == 404
    r_delete = client.delete('/nonexistent-route')
    assert r_delete.status_code == 404
    r_patch = client.patch('/nonexistent-route')
    assert r_patch.status_code == 404
from httpbin.core import app
client = app.test_client()

def test_prefix_of_known_route_returns_404():
    r_prefix = client.get('/cookie')
    assert r_prefix.status_code == 404
    r_exact = client.get('/cookies')
    assert r_exact.status_code == 200
    assert r_exact.status_code != 404
from httpbin.core import app
client = app.test_client()

def test_deeply_nested_unknown_path_returns_404():
    r = client.get('/a/b/c/d/e/f')
    assert r.status_code == 404
from httpbin.core import app
client = app.test_client()

def test_known_post_route_returns_200_unknown_returns_404():
    r_known = client.post('/post')
    assert r_known.status_code == 200
    r_unknown = client.post('/unknown-post-path')
    assert r_unknown.status_code == 404
from httpbin.core import app
client = app.test_client()

def test_root_slash_variant_unknown_returns_404():
    r = client.get('/xyz123')
    assert r.status_code == 404
    assert r.status_code != 400
    assert r.status_code != 200
    assert r.status_code != 500
    assert r.status_code != 405
