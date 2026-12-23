from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

create_resp = client.post("/players", json={"name":"John Doe","age":25})
assert create_resp.status_code == 201
player_id = create_resp.json()["id"]

update_resp = client.put(f"/players/{player_id}", json={"id":player_id,"name":"John Doe","age":26})
assert update_resp.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

create_resp = client.post("/players", json={"name":"Jane Doe","age":30})
assert create_resp.status_code == 201
player_id = create_resp.json()["id"]

update_resp = client.put(f"/players/{player_id}", json={"id":player_id+1,"name":"Jane Doe","age":31})
assert update_resp.status_code == 400

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

create_resp = client.post("/players", json={"name":"Bob","age":20})
assert create_resp.status_code == 201

update_resp = client.put("/players/0", json={"id":0,"name":"Bob","age":21})
assert update_resp.status_code == 404
