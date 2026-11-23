import os
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app import models

# Ensure DB is empty
db = SessionLocal()
db.query(models.Task).delete()
db.commit()
db.close()

client = TestClient(app)
response = client.get("/tasks/")
assert response.status_code == 200
assert response.json() == []

import os
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app import models

db = SessionLocal()
db.query(models.Task).delete()
db.commit()
db.close()

client = TestClient(app)
response = client.get("/tasks/?limit=0")
assert response.status_code == 422
assert any("greater than or equal to 1" in str(err) for err in response.json().get("detail", []))

import os
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app import models

db = SessionLocal()
db.query(models.Task).delete()
db.commit()
db.close()

client = TestClient(app)
# valid lower‑bound skip
resp_ok = client.get("/tasks/?skip=0")
assert resp_ok.status_code == 200
assert resp_ok.json() == []
# invalid skip just below bound
resp_bad = client.get("/tasks/?skip=-1")
assert resp_bad.status_code == 422
assert any("greater than or equal to 0" in str(err) for err in resp_bad.json().get("detail", []))
