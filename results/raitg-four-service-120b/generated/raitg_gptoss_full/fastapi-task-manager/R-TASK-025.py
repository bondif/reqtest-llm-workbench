from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# create a task
payload = {"title": "T1", "description": "Desc", "completed": False}
post_resp = client.post("/tasks/", json=payload)
assert post_resp.status_code == 201
assert post_resp.headers["content-type"].startswith("application/json")

# retrieve tasks list
get_resp = client.get("/tasks/")
assert get_resp.status_code == 200
assert get_resp.headers["content-type"].startswith("application/json")
assert isinstance(get_resp.json(), list)


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

resp = client.get("/tasks/999999")
assert resp.status_code == 404
assert resp.headers["content-type"].startswith("application/json")
assert resp.json().get("detail") == "Task with id 999999 not found"


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# ensure at least one task exists
payload = {"title": "BVA", "description": "test", "completed": False}
client.post("/tasks/", json=payload)

# minimum limit (1)
resp_min = client.get("/tasks/?limit=1")
assert resp_min.status_code == 200
assert resp_min.headers["content-type"].startswith("application/json")
assert len(resp_min.json()) <= 1

# maximum limit (1000)
resp_max = client.get("/tasks/?limit=1000")
assert resp_max.status_code == 200
assert resp_max.headers["content-type"].startswith("application/json")
assert len(resp_max.json()) <= 1000

# beyond maximum -> validation error
resp_over = client.get("/tasks/?limit=1001")
assert resp_over.status_code == 422
assert resp_over.headers["content-type"].startswith("application/json")
