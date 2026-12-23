import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

# NOTE: The OpenAPI specification is not provided, so we assume that the service exposes
# at least one echo endpoint at "/echo". If the actual endpoint differs, adjust the
# endpoint list accordingly.
ECHO_ENDPOINTS = ["/echo"]


@pytest.mark.parametrize("endpoint", ECHO_ENDPOINTS)
def test_echo_origin_header(endpoint):
    url = f"{BASE_URL}{endpoint}"

    # 1. Test without X-Forwarded-For header: origin should be the remote address.
    resp = requests.get(url, timeout=20)
    assert resp.status_code // 100 == 2, f"Unexpected status code {resp.status_code}"
    try:
        data = resp.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")
    assert isinstance(data, dict), "Response JSON is not a dictionary"
    assert "origin" in data, "Response JSON missing 'origin' field"
    # When running locally, the remote address is 127.0.0.1
    assert data["origin"] == "127.0.0.1", (
        f"Expected origin '127.0.0.1', got {data['origin']}"
    )

    # 2. Test with X-Forwarded-For header: origin should match the header value.
    custom_ip = "203.0.113.42"
    resp2 = requests.get(url, headers={"X-Forwarded-For": custom_ip}, timeout=20)
    assert resp2.status_code // 100 == 2, f"Unexpected status code {resp2.status_code}"
    try:
        data2 = resp2.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")
    assert isinstance(data2, dict), "Response JSON is not a dictionary"
    assert "origin" in data2, "Response JSON missing 'origin' field"
    assert data2["origin"] == custom_ip, (
        f"Expected origin '{custom_ip}', got {data2['origin']}"
    )
