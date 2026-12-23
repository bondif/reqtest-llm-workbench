from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Precondition: create 3 tasks
for i in range(3):
    client.post("/tasks/", json={"title": f"Task {i}"})

# Action: GET /tasks/
response = client.get("/tasks/")

assert response.status_code == 200

data = response.json()
assert isinstance(data, list)
assert len(data) == 3


from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Precondition: create 1 task
client.post("/tasks/", json={"title": "Task 0"})

# Action: GET /tasks/?skip=-1
response = client.get("/tasks/?skip=-1")

assert response.status_code == 400


from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Precondition: create 2 tasks
for i in range(2):
    client.post("/tasks/", json={"title": f"Task {i}"})

# Action: GET /tasks/?limit=0
response = client.get("/tasks/?limit=0")

assert response.status_code == 200

data = response.json()
assert isinstance(data, list)
assert len(data) == 0
