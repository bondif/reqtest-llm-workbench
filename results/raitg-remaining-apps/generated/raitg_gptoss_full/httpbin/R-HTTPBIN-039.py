import requests as app
url = "https://httpbin.org/anything"
headers = {
    "Origin": "https://example.com",
    "Access-Control-Request-Method": "POST",
    "Access-Control-Request-Headers": "Content-Type, Authorization"
}
response = app.options(url, headers=headers)
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
assert "Access-Control-Allow-Methods" in response.headers, "Missing Access-Control-Allow-Methods header"
assert "POST" in response.headers["Access-Control-Allow-Methods"], "POST not allowed"
assert "Access-Control-Allow-Headers" in response.headers, "Missing Access-Control-Allow-Headers header"
assert "Content-Type" in response.headers["Access-Control-Allow-Headers"], "Content-Type not allowed"
assert "Authorization" in response.headers["Access-Control-Allow-Headers"], "Authorization not allowed"

import requests as app
url = "https://httpbin.org/nonexistent"
response = app.options(url)
assert response.status_code == 404, f"Expected 404, got {response.status_code}"

import requests as app
url = "https://httpbin.org/anything"
# Generate 50 custom headers
custom_headers = {f"X-Custom-{i}": "value" for i in range(50)}
# Add required CORS preflight headers
custom_headers.update({
    "Origin": "https://example.com",
    "Access-Control-Request-Method": "GET",
    "Access-Control-Request-Headers": ", ".join(custom_headers.keys())
})
response = app.options(url, headers=custom_headers)
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
assert "Access-Control-Allow-Headers" in response.headers, "Missing Access-Control-Allow-Headers header"
