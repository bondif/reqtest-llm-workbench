from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

r1 = client.post("/tasks/", json={"title": "Done task", "completed": True})
assert r1.status_code == 201
assert r1.json()["completed"] == True

r2 = client.post("/tasks/", json={"title": "Pending task", "completed": False})
assert r2.status_code == 201
assert r2.json()["completed"] == False

r = client.get("/tasks/?completed=true")
assert r.status_code == 200
tasks = r.json()
assert isinstance(tasks, list)
assert len(tasks) >= 1
for t in tasks:
    assert t["completed"] == True
titles = [t["title"] for t in tasks]
assert "Done task" in titles
assert "Pending task" not in titles


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

r1 = client.post("/tasks/", json={"title": "Completed EP", "completed": True})
assert r1.status_code == 201

r2 = client.post("/tasks/", json={"title": "Incomplete EP", "completed": False})
assert r2.status_code == 201

r = client.get("/tasks/?completed=false")
assert r.status_code == 200
tasks = r.json()
assert isinstance(tasks, list)
assert len(tasks) >= 1
for t in tasks:
    assert t["completed"] == False
titles = [t["title"] for t in tasks]
assert "Incomplete EP" in titles
assert "Completed EP" not in titles


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

r = client.get("/tasks/?completed=notabool")
assert r.status_code == 422
body = r.json()
assert "detail" in body
assert isinstance(body["detail"], list)
assert len(body["detail"]) >= 1


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

r1 = client.post("/tasks/", json={"title": "BVA Done", "completed": True})
assert r1.status_code == 201

r2 = client.post("/tasks/", json={"title": "BVA Pending", "completed": False})
assert r2.status_code == 201

r = client.get("/tasks/")
assert r.status_code == 200
tasks = r.json()
assert isinstance(tasks, list)
titles = [t["title"] for t in tasks]
assert "BVA Done" in titles
assert "BVA Pending" in titles
completed_flags = [t["completed"] for t in tasks]
assert True in completed_flags
assert False in completed_flags


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

r1 = client.post("/tasks/", json={"title": "DT-Complete", "completed": True})
assert r1.status_code == 201
assert r1.json()["completed"] == True
assert r1.json()["title"] == "DT-Complete"

r2 = client.post("/tasks/", json={"title": "DT-Incomplete", "completed": False})
assert r2.status_code == 201
assert r2.json()["completed"] == False
assert r2.json()["title"] == "DT-Incomplete"

rt = client.get("/tasks/?completed=true")
assert rt.status_code == 200
true_tasks = rt.json()
assert len(true_tasks) == 1
assert true_tasks[0]["completed"] == True
assert true_tasks[0]["title"] == "DT-Complete"

rf = client.get("/tasks/?completed=false")
assert rf.status_code == 200
false_tasks = rf.json()
assert len(false_tasks) == 1
assert false_tasks[0]["completed"] == False
assert false_tasks[0]["title"] == "DT-Incomplete"


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

r1 = client.post("/tasks/", json={"title": "Only Incomplete", "completed": False})
assert r1.status_code == 201
assert r1.json()["completed"] == False

r = client.get("/tasks/?completed=true")
assert r.status_code == 200
tasks = r.json()
assert isinstance(tasks, list)
assert len(tasks) == 0
