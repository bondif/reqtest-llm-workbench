import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_cookies_set_percent_decode():
    # Unique test data: percent-encoded name and value that decode to valid cookie name/value
    encoded_name = "foo%2Dbar"   # decodes to "foo-bar"
    encoded_value = "baz%2Fqux"  # decodes to "baz/qux"
    decoded_name = "foo-bar"
    decoded_value = "baz/qux"

    url = f"{BASE_URL}/cookies/set/{encoded_name}/{encoded_value}"
    response = requests.get(url, timeout=20)

    # Accept any documented 2xx success code
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # The service should set a cookie with the decoded name and value
    cookie_value = response.cookies.get(decoded_name)
    assert cookie_value is not None, f"Cookie '{decoded_name}' not found in response"
    assert cookie_value == decoded_value, (
        f"Cookie value mismatch: expected '{decoded_value}', got '{cookie_value}'"
    )

    # If the service returns JSON containing the cookies, verify that as well
    try:
        json_data = response.json()
        if isinstance(json_data, dict) and "cookies" in json_data:
            assert json_data["cookies"].get(decoded_name) == decoded_value, (
                f"JSON cookies mismatch: expected '{decoded_value}', got "
                f"'{json_data['cookies'].get(decoded_name)}'"
            )
    except ValueError:
        # Response is not JSON; ignore
        pass
