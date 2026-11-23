from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_retrieve_existing_task_returns_200_with_full_body():
    payload = {"title": "Buy groceries", "description": "Milk and eggs"}
    post_r = client.post("/tasks", json=payload)
    assert post_r.status_code == 201 or post_r.status_code == 200
    created = post_r.json()
    task_id = created["id"]
    get_r = client.get(f"/tasks/{task_id}")
    assert get_r.status_code == 200
    body = get_r.json()
    assert body["id"] == task_id
    assert body["title"] == "Buy groceries"
    assert body["description"] == "Milk and eggs"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_retrieve_nonexistent_task_returns_404():
    get_r = client.get("/tasks/999999")
    assert get_r.status_code == 404
    body = get_r.json()
    assert "detail" in body
    detail = body["detail"]
    assert detail is not None
    assert detail != ""


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_retrieve_task_id_zero_returns_4xx():
    get_r = client.get("/tasks/0")
    assert get_r.status_code in (404, 422)
    assert get_r.status_code != 200
    assert get_r.status_code != 500


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_retrieve_task_with_string_id_returns_422():
    get_r = client.get("/tasks/abc")
    assert get_r.status_code == 422
    body = get_r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_retrieve_first_task_id_boundary_returns_200():
    payload = {"title": "Boundary Task", "description": "BVA test"}
    post_r = client.post("/tasks", json=payload)
    assert post_r.status_code in (200, 201)
    created = post_r.json()
    task_id = created["id"]
    get_r = client.get(f"/tasks/{task_id}")
    assert get_r.status_code == 200
    body = get_r.json()
    assert body["id"] == task_id
    assert body["title"] == "Boundary Task"
    if task_id > 1:
        below_r = client.get(f"/tasks/{task_id - 1}")
        assert below_r.status_code in (404, 200)
    above_r = client.get(f"/tasks/{task_id + 1}")
    assert above_r.status_code in (404, 200)
    assert above_r.status_code != 500


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_retrieve_task_response_fields_are_exact():
    payload = {"title": "Exact Field Task", "description": "Check every field"}
    post_r = client.post("/tasks", json=payload)
    assert post_r.status_code in (200, 201)
    created = post_r.json()
    task_id = created["id"]
    assert isinstance(task_id, int)
    get_r = client.get(f"/tasks/{task_id}")
    assert get_r.status_code == 200
    body = get_r.json()
    assert body["id"] == task_id
    assert body["id"] != task_id + 1
    assert body["id"] != task_id - 1
    assert body["title"] == "Exact Field Task"
    assert body["title"] != ""
    assert body["description"] == "Check every field"
    assert body["description"] != ""
