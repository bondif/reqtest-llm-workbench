import app
import requests

try:
    response = requests.put("https://httpbin.org/put", json={"key":"value"})
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
except Exception as e:
    raise AssertionError(f"Test failed: {e}")

import app
import requests

try:
    response = requests.get("https://httpbin.org/put")
    assert response.status_code == 405, f"Expected 405, got {response.status_code}"
except Exception as e:
    raise AssertionError(f"Test failed: {e}")

import app
import requests

try:
    response = requests.put("https://httpbin.org/put")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
except Exception as e:
    raise AssertionError(f"Test failed: {e}")
