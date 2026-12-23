def test_get_tasks_list_returns_json_content_type():
    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    r = client.get("/tasks")
    assert r.status_code == 200
    ct = r.headers.get("content-type", "")
    assert ct.startswith("application/json"), f"Expected application/json, got: {ct}"

test_get_tasks_list_returns_json_content_type()

def test_post_tasks_invalid_body_still_returns_json_content_type():
    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    r = client.post("/tasks", json={})
    assert r.status_code == 422
    ct = r.headers.get("content-type", "")
    assert ct.startswith("application/json"), f"Expected application/json on 422, got: {ct}"
    body = r.json()
    assert "detail" in body

test_post_tasks_invalid_body_still_returns_json_content_type()

def test_get_single_task_returns_json_content_type():
    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    payload = {"title": "boundary-task", "description": "bva test"}
    create_r = client.post("/tasks", json=payload)
    assert create_r.status_code in (200, 201)
    task_id = create_r.json().get("id")
    assert task_id is not None
    get_r = client.get(f"/tasks/{task_id}")
    assert get_r.status_code == 200
    ct = get_r.headers.get("content-type", "")
    assert ct.startswith("application/json"), f"Expected application/json, got: {ct}"
    body = get_r.json()
    assert body.get("id") == task_id

test_get_single_task_returns_json_content_type()

def test_get_nonexistent_task_404_returns_json_content_type():
    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    r = client.get("/tasks/999999")
    assert r.status_code == 404
    ct = r.headers.get("content-type", "")
    assert ct.startswith("application/json"), f"Expected application/json on 404, got: {ct}"
    body = r.json()
    assert isinstance(body, dict)
    assert "detail" in body

test_get_nonexistent_task_404_returns_json_content_type()

def test_put_task_update_returns_json_content_type():
    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    create_r = client.post("/tasks", json={"title": "original", "description": "desc"})
    assert create_r.status_code in (200, 201)
    task_id = create_r.json().get("id")
    assert task_id is not None
    update_r = client.put(f"/tasks/{task_id}", json={"title": "updated", "description": "new desc"})
    assert update_r.status_code == 200
    ct = update_r.headers.get("content-type", "")
    assert ct.startswith("application/json"), f"Expected application/json on PUT, got: {ct}"
    body = update_r.json()
    assert body.get("id") == task_id

test_put_task_update_returns_json_content_type()