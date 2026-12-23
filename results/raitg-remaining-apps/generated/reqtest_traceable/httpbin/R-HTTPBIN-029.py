import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
ENDPOINT = "/cookies"
FULL_URL = f"{BASE_URL}{ENDPOINT}"
TIMEOUT = 20  # seconds


def _get_response_with_cookies(cookies: dict | None = None) -> requests.Response:
    """
    Helper to send a GET request to /cookies with optional cookies.
    """
    jar = requests.cookies.RequestsCookieJar()
    if cookies:
        for name, value in cookies.items():
            jar.set(name, value)
    return requests.get(FULL_URL, cookies=jar, timeout=TIMEOUT)


def _assert_success_response(resp: requests.Response):
    """
    Assert that the response has a 2xx status code and JSON content type.
    """
    assert 200 <= resp.status_code < 300, f"Unexpected status code: {resp.status_code}"
    content_type = resp.headers.get("Content-Type", "")
    assert "application/json" in content_type, f"Unexpected Content-Type: {content_type}"


def _assert_json_body_is_dict(resp: requests.Response):
    """
    Assert that the response body is a JSON object (dict).
    """
    try:
        data = resp.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")
    assert isinstance(data, dict), f"Response JSON is not a dict: {type(data)}"
    return data


@pytest.mark.parametrize(
    "cookies,expected",
    [
        (
            {"test_cookie_1": "value1", "test_cookie_2": "value2"},
            {"test_cookie_1": "value1", "test_cookie_2": "value2"},
        ),
        (
            {"special_cookie": "value with spaces & symbols!@#"},
            {"special_cookie": "value with spaces & symbols!@#"},
        ),
    ],
)
def test_cookies_echo_basic(cookies, expected):
    """
    The system shall respond to GET /cookies with a JSON body listing all cookies present on the request.
    """
    resp = _get_response_with_cookies(cookies)
    _assert_success_response(resp)
    data = _assert_json_body_is_dict(resp)

    # Assuming response JSON is a dict mapping cookie names to values
    for name, value in expected.items():
        assert name in data, f"Missing cookie '{name}' in response"
        assert data[name] == value, f"Cookie '{name}' value mismatch: expected {value!r}, got {data[name]!r}"


def test_cookies_echo_no_cookies():
    """
    When no cookies are sent, the response JSON should be an empty object.
    """
    resp = _get_response_with_cookies()
    _assert_success_response(resp)
    data = _assert_json_body_is_dict(resp)
    assert data == {}, f"Expected empty dict for no cookies, got {data!r}"


@pytest.mark.parametrize(
    "cookies,expected",
    [
        (
            {"empty_value": ""},
            {"empty_value": ""},
        ),
        (
            {"unicode_cookie": "值"},
            {"unicode_cookie": "值"},
        ),
    ],
)
def test_cookies_echo_edge_cases(cookies, expected):
    """
    Test edge cases such as empty string values and Unicode cookie values.
    """
    resp = _get_response_with_cookies(cookies)
    _assert_success_response(resp)
    data = _assert_json_body_is_dict(resp)

    # Assuming response JSON is a dict mapping cookie names to values
    for name, value in expected.items():
        assert name in data, f"Missing cookie '{name}' in response"
        assert data[name] == value, f"Cookie '{name}' value mismatch: expected {value!r}, got {data[name]!r}"
