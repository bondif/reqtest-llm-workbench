from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

create_resp = client.post("/players", json={"name":"Test Player","age":25})
assert create_resp.status_code == 201
player_id = create_resp.json()["id"]

delete_resp = client.delete(f"/players/{player_id}")
assert delete_resp.status_code == 200
assert delete_resp.json() == {"detail":"Player deleted"}

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

delete_resp = client.delete("/players/999999")
assert delete_resp.status_code == 404
assert delete_resp.json() == {"detail":"Player not found"}

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

delete_resp = client.delete("/players/0")
assert delete_resp.status_code == 404
assert delete_resp.json() == {"detail":"Player not found"}
