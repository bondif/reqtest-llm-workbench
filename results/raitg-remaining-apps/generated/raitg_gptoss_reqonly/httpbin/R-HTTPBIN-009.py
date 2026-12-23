import requests
try:
    response = requests.patch('https://httpbin.org/patch', json={"key":"value"})
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
except Exception as e:
    assert False, f"Request failed: {e}"

import requests
try:
    response = requests.get('https://httpbin.org/patch')
    assert response.status_code == 405, f"Expected 405, got {response.status_code}"
except Exception as e:
    assert False, f"Request failed: {e}"

import requests
try:
    response = requests.patch('https://httpbin.org/patch')
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
except Exception as e:
    assert False, f"Request failed: {e}"
