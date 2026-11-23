from fastapi.testclient import TestClient\nfrom app import app\nclient = TestClient(app)\nresp = client.get("/health/")\nassert resp.status_code == 200\nassert resp.json() == {"status":"ok"}

from fastapi.testclient import TestClient\nfrom app import app\nclient = TestClient(app)\nresp = client.get("/health")\nassert resp.status_code == 404

import time\nfrom fastapi.testclient import TestClient\nfrom app import app\nclient = TestClient(app)\nt0 = time.time()\nresp = client.get("/health/")\nt1 = time.time()\nassert resp.status_code == 200\nelapsed = t1 - t0\nassert elapsed < 1.0
