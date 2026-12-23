from httpbin.core import app
client = app.test_client()

def test_patch_method_returns_200_with_expected_payload():
    r = client.patch('/patch', json={'key': 'value'})
    assert r.status_code == 200
    data = r.get_json()
    assert isinstance(data, dict)
    for key in ('url', 'args', 'form', 'data', 'origin', 'headers', 'files', 'json'):
        assert key in data
    assert data['json'] == {'key': 'value'}
from httpbin.core import app
client = app.test_client()

def test_get_on_patch_endpoint_returns_405():
    r = client.get('/patch')
    assert r.status_code == 405
    assert r.status_code != 404
    assert r.status_code != 200
    assert r.status_code != 400
from httpbin.core import app
client = app.test_client()

def test_post_on_patch_endpoint_returns_405():
    r = client.post('/patch', data={'foo': 'bar'})
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404
from httpbin.core import app
client = app.test_client()

def test_put_on_patch_endpoint_returns_405():
    r = client.put('/patch', data={'foo': 'bar'})
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404
from httpbin.core import app
client = app.test_client()

def test_delete_on_patch_endpoint_returns_405():
    r = client.delete('/patch')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404
from httpbin.core import app
client = app.test_client()

def test_head_on_patch_endpoint_returns_405():
    r = client.head('/patch')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404
    assert r.status_code != 400
from httpbin.core import app
client = app.test_client()

def test_all_non_patch_methods_return_exactly_405():
    methods_and_responses = [client.get('/patch'), client.post('/patch'), client.put('/patch'), client.delete('/patch')]
    for r in methods_and_responses:
        assert r.status_code == 405, f'Expected 405 but got {r.status_code}'
        assert r.status_code != 200
        assert r.status_code != 404
        assert r.status_code != 500
from httpbin.core import app
client = app.test_client()

def test_patch_status_code_is_exactly_200_not_201_or_204():
    r = client.patch('/patch')
    assert r.status_code == 200
    assert r.status_code != 201
    assert r.status_code != 204
    assert r.status_code != 405
    data = r.get_json()
    assert data is not None
    assert isinstance(data, dict)
from httpbin.core import app
client = app.test_client()

def test_405_status_code_boundary_not_404_not_406():
    r = client.get('/patch')
    assert r.status_code == 405
    assert r.status_code != 404
    assert r.status_code != 406
    assert r.status_code != 400
    assert r.status_code != 500
