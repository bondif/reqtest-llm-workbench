from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_supported_method_get_returns_2xx():
    create_resp = client.post("/tasks/", json={"title": "EP positive task", "description": None, "completed": False})
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]
    assert isinstance(task_id, int)

    get_resp = client.get(f"/tasks/{task_id}")
    assert get_resp.status_code == 200
    body = get_resp.json()
    assert body["id"] == task_id
    assert body["title"] == "EP positive task"
    assert body["completed"] == False


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_post_to_task_id_returns_405():
    create_resp = client.post("/tasks/", json={"title": "NEG post task", "description": None, "completed": False})
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    post_resp = client.post(f"/tasks/{task_id}", json={"title": "should fail", "completed": False})
    assert post_resp.status_code == 405
    assert post_resp.status_code != 200
    assert post_resp.status_code != 201
    assert post_resp.status_code != 404
    assert post_resp.status_code != 400


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_patch_to_task_id_returns_405():
    create_resp = client.post("/tasks/", json={"title": "DT patch task", "description": None, "completed": False})
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    patch_resp = client.patch(f"/tasks/{task_id}", json={"completed": True})
    assert patch_resp.status_code == 405
    assert patch_resp.status_code != 404
    assert patch_resp.status_code != 200
    assert patch_resp.status_code != 422


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_multiple_unsupported_methods_all_return_405():
    create_resp = client.post("/tasks/", json={"title": "BVA boundary task", "description": "desc", "completed": False})
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    # Unsupported: POST
    r_post = client.post(f"/tasks/{task_id}", json={"title": "x", "completed": False})
    assert r_post.status_code == 405

    # Unsupported: PATCH
    r_patch = client.patch(f"/tasks/{task_id}", json={"completed": True})
    assert r_patch.status_code == 405

    # Supported: GET must NOT be 405
    r_get = client.get(f"/tasks/{task_id}")
    assert r_get.status_code == 200
    assert r_get.status_code != 405

    # Supported: PUT must NOT be 405
    r_put = client.put(f"/tasks/{task_id}", json={"title": "updated", "completed": True})
    assert r_put.status_code == 200
    assert r_put.status_code != 405

    # Supported: DELETE must NOT be 405
    r_del = client.delete(f"/tasks/{task_id}")
    assert r_del.status_code == 204
    assert r_del.status_code != 405
