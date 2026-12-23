from app import app
import httpx

client = httpx.Client(app=app)
response = client.put("/players/1", json={"name":"John"})
assert response.status_code == 200

from app import app
import httpx

client = httpx.Client(app=app)
response = client.put("/players/1")
assert response.status_code == 422

from app import app
import httpx

client = httpx.Client(app=app)
response = client.put("/players/1", json={})
assert response.status_code == 200
