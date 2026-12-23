import uuid

import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds


@pytest.mark.timeout(TIMEOUT)
def test_put_idempotent_on_same_task():
    """
    Verify that performing a PUT with the same body on the same task_id
    results in the same terminal state (i.e., the resource representation
    returned by the API is identical for both requests).
    """
    # Retrieve existing tasks to obtain a valid task_id
    resp = requests.get(f"{BASE_URL}/tasks/", timeout=TIMEOUT)
    assert resp.status_code == 200, f"GET /tasks/ failed with status {resp.status_code}"
    tasks = resp.json()
    if not tasks:
        pytest.skip("No tasks available to test PUT idempotency")

    task_id = tasks[0]["id"]

    # Prepare a unique request body to avoid interference with other tests
    unique_title = f"test-title-{uuid.uuid4()}"
    body = {
        "title": unique_title,
        "description": "test description",
        "completed": False,
    }

    # First PUT request
    resp1 = requests.put(
        f"{BASE_URL}/tasks/{task_id}", json=body, timeout=TIMEOUT
    )
    assert resp1.status_code == 200, f"First PUT failed with status {resp1.status_code}"
    result1 = resp1.json()

    # Second PUT request with the same body
    resp2 = requests.put(
        f"{BASE_URL}/tasks/{task_id}", json=body, timeout=TIMEOUT
    )
    assert resp2.status_code == 200, f"Second PUT failed with status {resp2.status_code}"
    result2 = resp2.json()

    # The terminal state should be identical after both PUTs
    assert result1 == result2, "PUT operation is not idempotent: responses differ"

    # Optional: Verify that a subsequent GET returns the same state
    resp_get = requests.get(f"{BASE_URL}/tasks/{task_id}", timeout=TIMEOUT)
    assert resp_get.status_code == 200, f"GET after PUT failed with status {resp_get.status_code}"
    result_get = resp_get.json()
    assert result_get == result2, "GET after PUT does not match the PUT response"

    # Note: The specification does not guarantee that the 'updated_at' field
    # remains unchanged on repeated identical updates. The test assumes
    # idempotent behavior includes unchanged timestamps. If the service
    # updates timestamps on each PUT, this test will fail, indicating a
    # deviation from the requirement.
