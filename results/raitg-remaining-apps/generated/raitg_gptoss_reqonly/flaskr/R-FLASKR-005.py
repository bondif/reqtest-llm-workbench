from flaskr import app
client = app.test_client()
payload = {"username":"testuser","email":"test@example.com","password":"StrongPass123"}
try:
    resp = client.post("/auth/register", json=payload)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
except Exception as e:
    assert False, f"Test failed: {e}"

from flaskr import app
client = app.test_client()
payload = {"username":"testuser2","email":"test2@example.com"}
try:
    resp = client.post("/auth/register", json=payload)
    assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"
    assert "Password is required." in resp.get_data(as_text=True), "Missing error message"
except Exception as e:
    assert False, f"Test failed: {e}"

from flaskr import app
client = app.test_client()
payload = {"username":"testuser3","email":"test3@example.com","password":""}
try:
    resp = client.post("/auth/register", json=payload)
    assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"
    assert "Password is required." in resp.get_data(as_text=True), "Missing error message"
except Exception as e:
    assert False, f"Test failed: {e}"
