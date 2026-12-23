import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_set_cookies_single_pair():
    cookie_name = f"test_cookie_{uuid.uuid4().hex}"
    cookie_value = "test_value"
    params = {cookie_name: cookie_value}
    response = requests.get(f"{BASE_URL}/cookies/set", params=params, timeout=20)
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"
    # The system shall set a cookie for every k=v pair supplied in the query string.
    assert cookie_name in response.cookies, f"Cookie {cookie_name} not found in response"
    assert response.cookies.get(cookie_name) == cookie_value, f"Cookie {cookie_name} has unexpected value"

def test_set_cookies_multiple_pairs():
    # Generate three unique cookie names and values
    cookie_pairs = {
        f"test_cookie_{uuid.uuid4().hex}": "value1",
        f"test_cookie_{uuid.uuid4().hex}": "value2",
        f"test_cookie_{uuid.uuid4().hex}": "value3",
    }
    response = requests.get(f"{BASE_URL}/cookies/set", params=cookie_pairs, timeout=20)
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"
    # Verify that each supplied key-value pair results in a cookie being set
    for name, value in cookie_pairs.items():
        assert name in response.cookies, f"Cookie {name} not found in response"
        assert response.cookies.get(name) == value, f"Cookie {name} has unexpected value"

# Note: The OpenAPI specification does not document any other behavior for /cookies/set,
# so we do not test for additional side effects such as cookie path or domain.
