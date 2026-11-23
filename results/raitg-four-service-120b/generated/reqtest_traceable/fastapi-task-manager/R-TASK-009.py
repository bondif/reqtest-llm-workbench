import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_get_nonexistent_task_returns_404():
    # Assuming the endpoint for retrieving a task by ID follows the pattern /tasks/{id}
    # This is a common REST convention; adjust the path if the actual API differs.
    nonexistent_id = 99999999
    url = f"{BASE_URL}/tasks/{nonexistent_id}"
    response = requests.get(url, timeout=20)

    assert response.status_code == 404, f"Expected status code 404, got {response.status_code}"

    try:
        payload = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    assert payload.get("detail") == "Task not found", (
        f"Expected detail 'Task not found', got {payload.get('detail')}"
    )
