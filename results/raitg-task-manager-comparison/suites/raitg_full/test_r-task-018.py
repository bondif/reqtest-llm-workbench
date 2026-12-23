from fastapi.testclient import TestClient\nfrom app import app\nclient = TestClient(app)\nresponse = client.get("/")\nassert response.status_code == 200\nassert "Welcome" in response.text

from fastapi.testclient import TestClient\nfrom app import app\nclient = TestClient(app)\nresponse = client.post("/")\nassert response.status_code == 405

from fastapi.testclient import TestClient\nfrom app import app\nclient = TestClient(app)\nresponse = client.get("/")\nassert len(response.text) <= 200
