from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

create_resp = client.post("/tasks/", json={"title": "Test Task", "completed": False})
assert create_resp.status_code == 201
task_id = create_resp.json()["id"]
assert create_resp.json()["completed"] == False

put_resp = client.put(f"/tasks/{task_id}", json={"completed": True})
assert put_resp.status_code == 200
body = put_resp.json()
assert body["completed"] == True
assert body["id"] == task_id
assert body["title"] == "Test Task"

def test_mark_task_complete_positive():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    c = TestClient(app)
    cr = c.post("/tasks/", json={"title": "Test Task", "completed": False})
    assert cr.status_code == 201
    tid = cr.json()["id"]
    assert cr.json()["completed"] == False
    pr = c.put(f"/tasks/{tid}", json={"completed": True})
    assert pr.status_code == 200
    b = pr.json()
    assert b["completed"] == True
    assert b["id"] == tid
    assert b["title"] == "Test Task"


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

put_resp = client.put("/tasks/999999", json={"completed": True})
assert put_resp.status_code == 404
body = put_resp.json()
assert "detail" in body
assert "not found" in body["detail"].lower()

def test_mark_task_complete_nonexistent_task():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    c = TestClient(app)
    pr = c.put("/tasks/999999", json={"completed": True})
    assert pr.status_code == 404
    b = pr.json()
    assert "detail" in b
    assert "not found" in b["detail"].lower()


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

create_resp = client.post("/tasks/", json={"title": "Already Done", "completed": True})
assert create_resp.status_code == 201
task_id = create_resp.json()["id"]
assert create_resp.json()["completed"] == True

put_resp = client.put(f"/tasks/{task_id}", json={"completed": False})
assert put_resp.status_code == 200
body = put_resp.json()
assert body["completed"] == False
assert body["completed"] != True
assert body["id"] == task_id

def test_mark_task_complete_toggle_true_to_false():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    c = TestClient(app)
    cr = c.post("/tasks/", json={"title": "Already Done", "completed": True})
    assert cr.status_code == 201
    tid = cr.json()["id"]
    assert cr.json()["completed"] == True
    pr = c.put(f"/tasks/{tid}", json={"completed": False})
    assert pr.status_code == 200
    b = pr.json()
    assert b["completed"] == False
    assert b["completed"] != True
    assert b["id"] == tid


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

create_resp = client.post("/tasks/", json={"title": "Original Title", "completed": False})
assert create_resp.status_code == 201
task_id = create_resp.json()["id"]

put_resp = client.put(f"/tasks/{task_id}", json={"completed": True, "title": "Updated Title"})
assert put_resp.status_code == 200
body = put_resp.json()
assert body["completed"] == True
assert body["title"] == "Updated Title"
assert body["id"] == task_id

def test_mark_task_complete_with_other_fields():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    c = TestClient(app)
    cr = c.post("/tasks/", json={"title": "Original Title", "completed": False})
    assert cr.status_code == 201
    tid = cr.json()["id"]
    pr = c.put(f"/tasks/{tid}", json={"completed": True, "title": "Updated Title"})
    assert pr.status_code == 200
    b = pr.json()
    assert b["completed"] == True
    assert b["title"] == "Updated Title"
    assert b["id"] == tid


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

create_resp = client.post("/tasks/", json={"title": "Task", "completed": False})
assert create_resp.status_code == 201
task_id = create_resp.json()["id"]

put_resp = client.put(f"/tasks/{task_id}", json={"completed": "yes"})
assert put_resp.status_code == 422
body = put_resp.json()
assert "detail" in body

def test_mark_task_complete_invalid_payload_type():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    c = TestClient(app)
    cr = c.post("/tasks/", json={"title": "Task", "completed": False})
    assert cr.status_code == 201
    tid = cr.json()["id"]
    pr = c.put(f"/tasks/{tid}", json={"completed": "yes"})
    assert pr.status_code == 422
    b = pr.json()
    assert "detail" in b


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

create_resp = client.post("/tasks/", json={"title": "Persist Check", "completed": False})
assert create_resp.status_code == 201
task_id = create_resp.json()["id"]
assert create_resp.json()["completed"] == False

put_resp = client.put(f"/tasks/{task_id}", json={"completed": True})
assert put_resp.status_code == 200
assert put_resp.json()["completed"] == True

get_resp = client.get(f"/tasks/{task_id}")
assert get_resp.status_code == 200
body = get_resp.json()
assert body["completed"] == True
assert body["completed"] != False
assert body["id"] == task_id

def test_mark_task_complete_get_reflects_true():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    c = TestClient(app)
    cr = c.post("/tasks/", json={"title": "Persist Check", "completed": False})
    assert cr.status_code == 201
    tid = cr.json()["id"]
    assert cr.json()["completed"] == False
    pr = c.put(f"/tasks/{tid}", json={"completed": True})
    assert pr.status_code == 200
    assert pr.json()["completed"] == True
    gr = c.get(f"/tasks/{tid}")
    assert gr.status_code == 200
    b = gr.json()
    assert b["completed"] == True
    assert b["completed"] != False
    assert b["id"] == tid
