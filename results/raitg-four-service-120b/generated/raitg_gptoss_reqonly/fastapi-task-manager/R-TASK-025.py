from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

response = client.get('/tasks')
assert response.status_code == 200
assert response.headers['content-type'] == 'application/json'
assert isinstance(response.json(), list)


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

payload = {"description": "Missing title"}
response = client.post('/tasks', json=payload)
assert response.status_code == 422
assert response.headers['content-type'] == 'application/json'
assert isinstance(response.json(), dict)
assert 'detail' in response.json()


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

create_resp = client.post('/tasks', json={"title": "tmp", "description": "tmp"})
assert create_resp.status_code == 201
task_id = create_resp.json()["id"]

valid_resp = client.get(f'/tasks/{task_id}')
assert valid_resp.status_code == 200
assert valid_resp.headers['content-type'] == 'application/json'
assert isinstance(valid_resp.json(), dict)

invalid_resp = client.get(f'/tasks/{task_id - 1}')
assert invalid_resp.status_code == 404
assert invalid_resp.headers['content-type'] == 'application/json'
assert isinstance(invalid_resp.json(), dict)
