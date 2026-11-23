from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# create first task
r1 = client.post("/tasks/", json={"title": "Task A", "description": "Desc A", "completed": False})
assert r1.status_code == 201
# create second task
r2 = client.post("/tasks/", json={"title": "Task B", "description": "Desc B", "completed": True})
assert r2.status_code == 201
# list all tasks
r = client.get("/tasks/")
assert r.status_code == 200
tasks = r.json()
assert isinstance(tasks, list)
assert len(tasks) == 2
titles = {t["title"] for t in tasks}
assert titles == {"Task A", "Task B"}

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
resp = client.get("/tasks/?limit=0")
assert resp.status_code == 422
err = resp.json()
assert err["detail"][0]["type"] == "value_error.number.not_ge"
assert err["detail"][0]["ctx"]["limit"] == 1

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# create two tasks
for i in range(2):
    r = client.post("/tasks/", json={"title": f"B{i}", "description": "", "completed": False})
    assert r.status_code == 201
# request with limit at maximum allowed (1000)
resp_max = client.get("/tasks/?limit=1000")
assert resp_max.status_code == 200
assert len(resp_max.json()) == 2
# request with limit just above maximum (1001)
resp_over = client.get("/tasks/?limit=1001")
assert resp_over.status_code == 422
err = resp_over.json()
assert err["detail"][0]["type"] == "value_error.number.not_le"
assert err["detail"][0]["ctx"]["limit"] == 1000
