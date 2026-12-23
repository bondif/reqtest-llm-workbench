import requests as app
url = "https://httpbin.org/patch"
payload = {"key": "value"}
headers = {"Content-Type": "application/json"}
response = app.patch(url, json=payload, headers=headers)
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
data = response.json()
assert "url" in data, "Missing 'url' in response"
assert "args" in data, "Missing 'args'"
assert "headers" in data, "Missing 'headers'"
assert "form" in data, "Missing 'form'"
assert "data" in data, "Missing 'data'"
assert "files" in data, "Missing 'files'"
assert "json" in data, "Missing 'json'"
assert "origin" in data, "Missing 'origin'"
assert data["json"] == payload, f"Expected json payload {payload}, got {data['json']}"

import requests as app
url = "https://httpbin.org/patch"
malformed = "{\"key\": \"value\""  # missing closing brace
headers = {"Content-Type": "application/json"}
response = app.patch(url, data=malformed, headers=headers)
assert response.status_code == 400, f"Expected 400, got {response.status_code}"

import requests as app
url = "https://httpbin.org/patch"
payload = {}
headers = {"Content-Type": "application/json"}
response = app.patch(url, json=payload, headers=headers)
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
data = response.json()
assert data["json"] == payload, f"Expected empty json payload, got {data['json']}"
