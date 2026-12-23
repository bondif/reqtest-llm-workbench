from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)

def test_put_idempotent_same_payload_returns_same_state():
    post_r = client.post('/tasks', json={'title': 'Original', 'description': 'orig', 'completed': False})
    assert post_r.status_code == 201
    task_id = post_r.json()['id']
    payload = {'title': 'Idempotent Task', 'description': 'desc', 'completed': False}
    r1 = client.put(f'/tasks/{task_id}', json=payload)
    assert r1.status_code == 200
    body1 = r1.json()
    assert body1['title'] == 'Idempotent Task'
    assert body1['description'] == 'desc'
    assert body1['completed'] == False
    assert body1['id'] == task_id
    r2 = client.put(f'/tasks/{task_id}', json=payload)
    assert r2.status_code == 200
    body2 = r2.json()
    assert body2['title'] == 'Idempotent Task'
    assert body2['description'] == 'desc'
    assert body2['completed'] == False
    assert body2['id'] == task_id
    assert body1['title'] == body2['title']
    assert body1['description'] == body2['description']
    assert body1['completed'] == body2['completed']
    assert body1['id'] == body2['id']

test_put_idempotent_same_payload_returns_same_state()

from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)

def test_put_nonexistent_task_returns_404():
    payload = {'title': 'Ghost Task', 'description': 'no task', 'completed': False}
    r1 = client.put('/tasks/999999', json=payload)
    assert r1.status_code == 404
    body1 = r1.json()
    assert 'detail' in body1
    r2 = client.put('/tasks/999999', json=payload)
    assert r2.status_code == 404
    body2 = r2.json()
    assert 'detail' in body2
    assert body1['detail'] == body2['detail']

test_put_nonexistent_task_returns_404()

from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)

def test_put_idempotent_boundary_task_id_one():
    post_r = client.post('/tasks', json={'title': 'Boundary Seed', 'description': 'seed', 'completed': False})
    assert post_r.status_code == 201
    task_id = post_r.json()['id']
    payload = {'title': 'Boundary Title', 'description': 'boundary desc', 'completed': True}
    responses = []
    for _ in range(3):
        r = client.put(f'/tasks/{task_id}', json=payload)
        assert r.status_code == 200
        responses.append(r.json())
    for body in responses:
        assert body['title'] == 'Boundary Title'
        assert body['description'] == 'boundary desc'
        assert body['completed'] == True
        assert body['id'] == task_id
    assert responses[0]['title'] == responses[1]['title'] == responses[2]['title']
    assert responses[0]['completed'] == responses[1]['completed'] == responses[2]['completed']
    assert responses[0]['id'] == responses[1]['id'] == responses[2]['id']

test_put_idempotent_boundary_task_id_one()

from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)

def test_put_idempotent_state_transition_created_to_updated():
    post_r = client.post('/tasks', json={'title': 'STC Task', 'description': 'stc', 'completed': False})
    assert post_r.status_code == 201
    task_id = post_r.json()['id']
    assert post_r.json()['completed'] == False
    payload = {'title': 'STC Task Updated', 'description': 'stc updated', 'completed': True}
    r1 = client.put(f'/tasks/{task_id}', json=payload)
    assert r1.status_code == 200
    assert r1.json()['completed'] == True
    assert r1.json()['title'] == 'STC Task Updated'
    assert r1.json()['id'] == task_id
    r2 = client.put(f'/tasks/{task_id}', json=payload)
    assert r2.status_code == 200
    assert r2.json()['completed'] == True
    assert r2.json()['title'] == 'STC Task Updated'
    assert r2.json()['id'] == task_id
    get_r = client.get(f'/tasks/{task_id}')
    assert get_r.status_code == 200
    assert get_r.json()['completed'] == True
    assert get_r.json()['title'] == 'STC Task Updated'
    assert get_r.json()['id'] == task_id

test_put_idempotent_state_transition_created_to_updated()

from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)

def test_put_missing_required_field_returns_422_consistently():
    post_r = client.post('/tasks', json={'title': 'DT Task', 'description': 'dt', 'completed': False})
    assert post_r.status_code == 201
    task_id = post_r.json()['id']
    bad_payload = {'description': 'no title here', 'completed': False}
    r1 = client.put(f'/tasks/{task_id}', json=bad_payload)
    assert r1.status_code == 422
    body1 = r1.json()
    assert 'detail' in body1
    r2 = client.put(f'/tasks/{task_id}', json=bad_payload)
    assert r2.status_code == 422
    body2 = r2.json()
    assert 'detail' in body2
    get_r = client.get(f'/tasks/{task_id}')
    assert get_r.status_code == 200
    assert get_r.json()['title'] == 'DT Task'
    assert get_r.json()['completed'] == False

test_put_missing_required_field_returns_422_consistently()