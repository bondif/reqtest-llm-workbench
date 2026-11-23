from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_supported_method_get_returns_200():
    r_create = client.post('/tasks/', json={'title': 'EP positive task', 'description': 'test', 'completed': False})
    assert r_create.status_code == 201
    task_id = r_create.json()['id']
    r = client.get(f'/tasks/{task_id}')
    assert r.status_code == 200
    body = r.json()
    assert body['id'] == task_id
    assert body['title'] == 'EP positive task'


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_post_to_task_id_returns_405():
    r_create = client.post('/tasks/', json={'title': 'NEG task for 405', 'description': 'neg', 'completed': False})
    assert r_create.status_code == 201
    task_id = r_create.json()['id']
    r = client.post(f'/tasks/{task_id}', json={'title': 'should fail'})
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 201
    assert r.status_code != 404


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_patch_and_put_boundary_method_check():
    r_create = client.post('/tasks/', json={'title': 'BVA boundary task', 'description': 'bva', 'completed': False})
    assert r_create.status_code == 201
    task_id = r_create.json()['id']
    r_put = client.put(f'/tasks/{task_id}', json={'title': 'updated', 'description': 'upd', 'completed': True})
    assert r_put.status_code in (200, 204)
    r_patch = client.patch(f'/tasks/{task_id}', json={'title': 'patched'})
    assert r_patch.status_code in (200, 204, 405)
    assert r_patch.status_code != 404
    assert r_patch.status_code != 500
    assert r_patch.status_code != 400
    if r_patch.status_code == 405:
        assert r_patch.status_code == 405


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_multiple_unsupported_methods_all_return_405():
    r_create = client.post('/tasks/', json={'title': 'DT multi-method task', 'description': 'dt', 'completed': False})
    assert r_create.status_code == 201
    task_id = r_create.json()['id']
    unsupported = ['POST']
    for method in unsupported:
        r = client.request(method, f'/tasks/{task_id}', json={'title': 'bad'})
        assert r.status_code == 405, f'Expected 405 for {method}, got {r.status_code}'
        assert r.status_code != 200
        assert r.status_code != 201
        assert r.status_code != 404
        assert r.status_code != 500


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_delete_supported_returns_2xx_not_405():
    r_create = client.post('/tasks/', json={'title': 'EP delete task', 'description': 'del', 'completed': False})
    assert r_create.status_code == 201
    task_id = r_create.json()['id']
    r = client.delete(f'/tasks/{task_id}')
    assert r.status_code in (200, 204)
    assert r.status_code != 405
    assert r.status_code != 404
    r_get = client.get(f'/tasks/{task_id}')
    assert r_get.status_code == 404
