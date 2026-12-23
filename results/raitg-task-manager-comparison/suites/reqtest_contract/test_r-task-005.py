import uuid
import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds

@pytest.mark.timeout(TIMEOUT)
def test_skip_and_limit_on_get_tasks():
    """
    Test that GET /tasks/ correctly skips the first 'skip' items and caps the returned count at 'limit'
    when both query parameters are supplied.
    """
    # Create 6 tasks to test skip=2 and limit=3
    created_ids = []
    for i in range(6):
        title = f"test-task-{i}-{uuid.uuid4()}"
        payload = {"title": title}
        resp = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=TIMEOUT)
        assert resp.status_code == 201, f"Task creation failed: {resp.text}"
        task = resp.json()
        # The spec guarantees that 'id' is present in the response
        created_ids.append(task["id"])

    # Ensure we have the expected number of tasks
    assert len(created_ids) == 6, "Unexpected number of tasks created"

    # Perform GET with skip=2 and limit=3
    params = {"skip": 2, "limit": 3}
    resp = requests.get(f"{BASE_URL}/tasks/", params=params, timeout=TIMEOUT)
    assert resp.status_code == 200, f"GET /tasks/ failed: {resp.text}"
    tasks = resp.json()
    # The spec defines the response as an array of task objects
    assert isinstance(tasks, list), "Response is not a list"

    # The requirement expects exactly 'limit' items returned
    assert len(tasks) == params["limit"], f"Expected {params['limit']} tasks, got {len(tasks)}"

    # Extract returned ids
    returned_ids = [task["id"] for task in tasks]

    # The spec does not explicitly state ordering, but the requirement implies that
    # the first 'skip' items are omitted from the original order. We assume the
    # service returns tasks sorted by ascending id (creation order). This is a
    # reasonable assumption for a typical implementation, but if the service
    # orders differently, this test may need adjustment.
    expected_ids = created_ids[params["skip"]:params["skip"] + params["limit"]]
    assert returned_ids == expected_ids, (
        f"Returned ids {returned_ids} do not match expected slice {expected_ids}"
    )
