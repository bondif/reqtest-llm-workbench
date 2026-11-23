from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.delete('/players/')
assert resp.status_code == 405
# FastAPI returns a JSON body with a 'detail' key for 405
assert resp.json().get('detail') == 'Method Not Allowed'

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.delete('/players/squadnumber/9999')
assert resp.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.get('/players/')
assert resp.status_code == 200
assert resp.json() == []
