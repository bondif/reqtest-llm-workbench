import uuid
import pytest
import requests

BASE_URL = "http://testserver"

def create_task(title: str) -> int:
    """Create a task and return its ID."""
    payload = {"title": title}
    response = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=20)
    response.raise_for_status()  # 201 expected for a successful creation
    return response.json()["id"]

def test_skip_and_limit_behavior():
    """
    Verify that when both 'skip' and 'limit' query parameters are supplied to GET /tasks/,
    the system skips the first 'skip' items and returns at most 'limit' items.
    """
    # Create a known number of tasks (10) with unique titles to avoid collisions.
    created_ids = []
    for _ in range(10):
        unique_title = f"Task {uuid.uuid4()}"
        created_ids.append(create_task(unique_title))

    skip = 3
    limit = 5
    params = {"skip": skip, "limit": limit}

    # Perform the GET request with both parameters.
    response = requests.get(f"{BASE_URL}/tasks/", params=params, timeout=20)
    assert response.status_code == 200, f"Unexpected status code: {response.status_code}"
    tasks = response.json()

    # The expected number of returned tasks is the smaller of 'limit' and the remaining tasks after skipping.
    expected_count = min(limit, len(created_ids) - skip)
    assert len(tasks) == expected_count, (
        f"Expected {expected_count} tasks, got {len(tasks)}"
    )

    # The IDs of the returned tasks should match the IDs of the tasks that were not skipped,
    # up to the limit. The API is expected to return tasks in creation order (ascending ID).
    # Note: The OpenAPI spec does not explicitly guarantee ordering, but this is a common
    # implementation detail. If ordering is not guaranteed, this assertion may need adjustment.
    expected_ids = created_ids[skip : skip + limit]
    returned_ids = [task["id"] for task in tasks]
    assert returned_ids == expected_ids, (
        f"Expected task IDs {expected_ids}, got {returned_ids}"
    )

    # Additionally, ensure that the returned list does not exceed the specified limit.
    assert len(tasks) <= limit, f"Returned more than the limit of {limit} tasks"

    # Clean up: delete the created tasks to keep the test environment tidy.
    for task_id in created_ids:
        delete_response = requests.delete(f"{BASE_URL}/tasks/{task_id}", timeout=20)
        # 204 No Content is expected for a successful deletion; ignore if already deleted.
        if delete_response.status_code not in (204, 404):
            delete_response.raise_for_status()
