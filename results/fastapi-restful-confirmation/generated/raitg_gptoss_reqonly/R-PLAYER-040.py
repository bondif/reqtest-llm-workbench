from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
# find status code for POST /players/
route = next(r for r in app.routes if r.path == "/players/" and "POST" in r.methods)
expected_status = route.status_code
payload = {"name":"John Doe","age":30,"team":"Eagles"}
resp = client.post("/players/", json=payload)
assert resp.status_code == expected_status
data = resp.json()
assert data["name"] == "John Doe"
assert data["age"] == 30
assert data["team"] == "Eagles"
assert "nickname" not in data or data["nickname"] is None

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {"name":"Jane Doe","age":25,"team":"Falcons","nickname":123}
resp = client.post("/players/", json=payload)
assert resp.status_code == 422

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
# find status code for POST /players/
route = next(r for r in app.routes if r.path == "/players/" and "POST" in r.methods)
expected_status = route.status_code
payload = {"name":"Alice","age":22,"team":"Hawks","nickname":""}
resp = client.post("/players/", json=payload)
assert resp.status_code == expected_status
data = resp.json()
assert data["nickname"] == ""
