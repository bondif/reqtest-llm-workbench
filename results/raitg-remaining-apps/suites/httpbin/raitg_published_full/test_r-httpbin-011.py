from httpbin.core import app
client = app.test_client()

def test_delete_method_returns_200():
    r = client.delete('/delete')
    assert r.status_code == 200
    data = r.get_json()
    assert isinstance(data, dict)
    for key in ('url', 'args', 'headers', 'origin'):
        assert key in data
from httpbin.core import app
client = app.test_client()

def test_get_on_delete_returns_405():
    r = client.get('/delete')
    assert r.status_code == 405
from httpbin.core import app
client = app.test_client()

def test_post_on_delete_returns_405():
    r = client.post('/delete')
    assert r.status_code == 405
from httpbin.core import app
client = app.test_client()

def test_put_on_delete_returns_405():
    r = client.put('/delete')
    assert r.status_code == 405
from httpbin.core import app
client = app.test_client()

def test_patch_on_delete_returns_405():
    r = client.patch('/delete')
    assert r.status_code == 405
from httpbin.core import app
client = app.test_client()

def test_delete_status_not_405():
    r = client.delete('/delete')
    assert r.status_code == 200
    assert r.status_code != 405
from httpbin.core import app
client = app.test_client()

def test_wrong_methods_all_return_405_not_200():
    wrong_responses = [client.get('/delete'), client.post('/delete'), client.put('/delete'), client.patch('/delete')]
    for r in wrong_responses:
        assert r.status_code == 405
        assert r.status_code != 200
from httpbin.core import app
client = app.test_client()

def test_delete_response_json_structure():
    r = client.delete('/delete?foo=bar')
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    for key in ('url', 'args', 'form', 'data', 'origin', 'headers', 'files', 'json'):
        assert key in data
    assert data['args'] == {'foo': 'bar'}
from httpbin.core import app
client = app.test_client()

def test_405_response_allows_delete_method():
    r = client.get('/delete')
    assert r.status_code == 405
    allow_header = r.headers.get('Allow', '')
    assert 'DELETE' in allow_header
