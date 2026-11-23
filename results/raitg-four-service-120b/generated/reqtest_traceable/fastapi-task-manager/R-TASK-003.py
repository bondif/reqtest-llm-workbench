import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# NOTE: The OpenAPI specification provided is empty, so the exact path and HTTP method
# for the operation that validates the `title` field are unknown.
# Replace `ENDPOINT` and `HTTP_METHOD` with the correct values for the target service.
ENDPOINT = "/items"  # <-- uncertain: adjust to the actual endpoint handling a `title` field
HTTP_METHOD = "post"  # <-- uncertain: adjust to the correct HTTP verb (e.g., POST, PUT, PATCH)

def _make_request(payload):
    url = f"{BASE_URL}{ENDPOINT}"
    if HTTP_METHOD.lower() == "post":
        return requests.post(url, json=payload, timeout=20)
    elif HTTP_METHOD.lower() == "put":
        return requests.put(url, json=payload, timeout=20)
    elif HTTP_METHOD.lower() == "patch":
        return requests.patch(url, json=payload, timeout=20)
    else:
        raise ValueError(f"Unsupported HTTP_METHOD: {HTTP_METHOD}")

def test_title_field_must_be_string():
    """
    The system shall respond with HTTP 422 when the `title` field is not a string.
    """
    # Provide a non-string value for `title` (e.g., an integer) while keeping other
    # required fields (if any) as plausible placeholders.
    payload = {
        "title": 12345,          # non-string value to trigger validation error
        "description": "Test",  # placeholder for other possible required fields
    }

    response = _make_request(payload)

    # Assert that the response status code is 422 as required.
    assert response.status_code == 422, (
        f"Expected HTTP 422 for non-string title, got {response.status_code}. "
        f"Response body: {response.text}"
    )
