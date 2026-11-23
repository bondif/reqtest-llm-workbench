import pytest
import requests
import uuid

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def create_task():
    """
    Attempt to create a task using POST /tasks.
    Returns the created task's identifier if successful, otherwise None.
    """
    url = f"{BASE_URL}/tasks"
    # The payload is minimal; adjust according to the actual API if needed.
    payload = {"title": f"test-{uuid.uuid4()}"}
    try:
        resp = requests.post(url, json=payload, timeout=TIMEOUT)
    except requests.RequestException:
        return None

    # Accept any documented 2xx success code (we have no spec, so we accept 200‑299).
    if 200 <= resp.status_code < 300:
        # Try common ways the service might return the new ID.
        try:
            data = resp.json()
            if isinstance(data, dict) and "id" in data:
                return str(data["id"])
        except ValueError:
            pass

        # Fallback: look for a Location header that ends with the ID.
        location = resp.headers.get("Location")
        if location:
            return location.rstrip("/").split("/")[-1]

    # If creation failed or we couldn't extract an ID, return None.
    return None


@pytest.mark.parametrize("method", ["PATCH", "PUT", "DELETE", "TRACE"])
def test_unsupported_method_returns_405(method):
    """
    The system shall respond with HTTP 405 when using an unsupported method
    against /tasks/{task_id}.
    """
    task_id = create_task()
    if not task_id:
        # Unable to create a task; use a placeholder ID.
        # This introduces uncertainty because the endpoint might return 404
        # for a non‑existent resource before evaluating the method.
        task_id = "placeholder-id"

    url = f"{BASE_URL}/tasks/{task_id}"
    request_func = getattr(requests, method.lower())

    try:
        response = request_func(url, timeout=TIMEOUT)
    except requests.RequestException as exc:
        pytest.fail(f"Request using method {method} raised an exception: {exc}")

    # Assert that the response status code is 405 as required.
    assert response.status_code == 405, (
        f"Expected HTTP 405 for unsupported method {method} on "
        f"/tasks/{{task_id}}, got {response.status_code}"
    )
