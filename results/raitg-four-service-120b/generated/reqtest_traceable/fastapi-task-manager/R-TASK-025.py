import pytest
import requests
from typing import Any, Dict, List, Tuple

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

# Define a set of typical /tasks endpoints to exercise.
# The payloads are minimal and may need adjustment for a real service.
ENDPOINTS: List[Tuple[str, str, Dict[str, Any]]] = [
    ("GET", "/tasks", {}),                     # list tasks
    ("POST", "/tasks", {"title": "sample"}),   # create task
    ("GET", "/tasks/1", {}),                   # retrieve a specific task
    ("PUT", "/tasks/1", {"title": "updated"}), # update a specific task
    ("DELETE", "/tasks/1", {}),                # delete a specific task
]

def make_request(method: str, path: str, json_body: Dict[str, Any]) -> requests.Response:
    url = f"{BASE_URL}{path}"
    request_func = getattr(requests, method.lower())
    # For methods that typically do not send a body, omit the json argument.
    if method.upper() in {"GET", "DELETE"}:
        return request_func(url, timeout=TIMEOUT)
    else:
        return request_func(url, json=json_body, timeout=TIMEOUT)

@pytest.mark.parametrize("method,path,json_body", ENDPOINTS)
def test_tasks_endpoints_return_json_content_type(method: str, path: str, json_body: Dict[str, Any]):
    """
    Verify that any /tasks endpoint which returns a response body
    uses the 'application/json' Content-Type header, as required.
    """
    try:
        response = make_request(method, path, json_body)
    except requests.RequestException as exc:
        pytest.fail(f"Request to {method} {path} failed with exception: {exc}")

    # Consider only successful 2xx responses that contain a body.
    if 200 <= response.status_code < 300 and response.content:
        content_type = response.headers.get("Content-Type", "")
        assert "application/json" in content_type.lower(), (
            f"Expected 'application/json' Content-Type for {method} {path} "
            f"but got '{content_type}'."
        )
    else:
        # No assertion needed for non-2xx responses or empty bodies.
        # This is intentional: the requirement applies only when a body is returned.
        pass

# Note: The OpenAPI specification provided is empty, so the exact set of /tasks
# endpoints is not documented. The list above uses common CRUD patterns; adjust
# as necessary for the actual service implementation.
