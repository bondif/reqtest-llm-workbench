from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.delete('/players/')
assert response.status_code == 405

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.delete('/players/')
assert response.status_code != 200

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.delete('/players/')
assert response.status_code == 405
assert response.content == b''
