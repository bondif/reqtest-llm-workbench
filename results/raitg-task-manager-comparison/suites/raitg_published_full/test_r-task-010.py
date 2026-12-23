from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_update_task_all_fields_returns_200_with_updated_body():
    r = client.post("/tasks/", json={"title": "Original", "description": "Old desc", "completed": False})
    assert r.status_code == 201
    task_id = r.json()["id"]
    original_created_at = r.json()["created_at"]

    r2 = client.put(f"/tasks/{task_id}", json={"title": "Updated", "description": "New desc", "completed": True})
    assert r2.status_code == 200
    body = r2.json()
    assert body["id"] == task_id
    assert body["title"] == "Updated"
    assert body["description"] == "New desc"
    assert body["completed"] == True
    assert body["created_at"] == original_created_at


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_update_task_nonexistent_id_returns_404():
    r = client.put("/tasks/999999", json={"title": "Ghost"})
    assert r.status_code == 404
    body = r.json()
    assert "detail" in body
    assert "999999" in body["detail"]


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_update_task_title_at_min_boundary_1_char():
    r = client.post("/tasks/", json={"title": "Seed"})
    assert r.status_code == 201
    task_id = r.json()["id"]

    r2 = client.put(f"/tasks/{task_id}", json={"title": "A"})
    assert r2.status_code == 200
    assert r2.json()["title"] == "A"


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_update_task_title_empty_string_returns_422():
    r = client.post("/tasks/", json={"title": "Seed"})
    assert r.status_code == 201
    task_id = r.json()["id"]

    r2 = client.put(f"/tasks/{task_id}", json={"title": ""})
    assert r2.status_code == 422


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_update_task_title_at_max_boundary_100_chars():
    r = client.post("/tasks/", json={"title": "Seed"})
    assert r.status_code == 201
    task_id = r.json()["id"]

    title_100 = "x" * 100
    r2 = client.put(f"/tasks/{task_id}", json={"title": title_100})
    assert r2.status_code == 200
    assert r2.json()["title"] == title_100
    assert len(r2.json()["title"]) == 100


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_update_task_title_101_chars_returns_422():
    r = client.post("/tasks/", json={"title": "Seed"})
    assert r.status_code == 201
    task_id = r.json()["id"]

    title_101 = "x" * 101
    r2 = client.put(f"/tasks/{task_id}", json={"title": title_101})
    assert r2.status_code == 422


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_update_task_partial_update_only_completed_field():
    r = client.post("/tasks/", json={"title": "PartialTest", "completed": False})
    assert r.status_code == 201
    task_id = r.json()["id"]

    r2 = client.put(f"/tasks/{task_id}", json={"completed": True})
    assert r2.status_code == 200
    body = r2.json()
    assert body["completed"] == True
    assert body["title"] == "PartialTest"
    assert body["id"] == task_id


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_update_task_completed_toggle_false_to_true_to_false():
    r = client.post("/tasks/", json={"title": "Toggle", "completed": False})
    assert r.status_code == 201
    task_id = r.json()["id"]
    assert r.json()["completed"] == False

    r2 = client.put(f"/tasks/{task_id}", json={"completed": True})
    assert r2.status_code == 200
    assert r2.json()["completed"] == True

    r3 = client.put(f"/tasks/{task_id}", json={"completed": False})
    assert r3.status_code == 200
    assert r3.json()["completed"] == False


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_update_task_description_at_max_boundary_500_chars():
    r = client.post("/tasks/", json={"title": "DescBound"})
    assert r.status_code == 201
    task_id = r.json()["id"]

    desc_500 = "d" * 500
    r2 = client.put(f"/tasks/{task_id}", json={"description": desc_500})
    assert r2.status_code == 200
    assert r2.json()["description"] == desc_500
    assert len(r2.json()["description"]) == 500


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_update_task_description_501_chars_returns_422():
    r = client.post("/tasks/", json={"title": "DescOver"})
    assert r.status_code == 201
    task_id = r.json()["id"]

    desc_501 = "d" * 501
    r2 = client.put(f"/tasks/{task_id}", json={"description": desc_501})
    assert r2.status_code == 422


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_update_task_response_contains_required_schema_fields():
    r = client.post("/tasks/", json={"title": "SchemaCheck", "description": "desc", "completed": False})
    assert r.status_code == 201
    task_id = r.json()["id"]

    r2 = client.put(f"/tasks/{task_id}", json={"title": "SchemaUpdated"})
    assert r2.status_code == 200
    body = r2.json()
    assert "id" in body
    assert "title" in body
    assert "description" in body
    assert "completed" in body
    assert "created_at" in body
    assert body["id"] == task_id
    assert body["title"] == "SchemaUpdated"
    assert body["completed"] == False


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_update_task_with_empty_body_returns_200_unchanged():
    r = client.post("/tasks/", json={"title": "NoChange", "description": "keep", "completed": False})
    assert r.status_code == 201
    task_id = r.json()["id"]

    r2 = client.put(f"/tasks/{task_id}", json={})
    assert r2.status_code == 200
    body = r2.json()
    assert body["id"] == task_id
    assert body["title"] == "NoChange"
    assert body["description"] == "keep"
    assert body["completed"] == False
