import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds per request


def create_task(title, description=None, completed=False):
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    payload["completed"] = completed
    resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 201, f"Task creation failed: {resp.status_code} {resp.text}"
    return resp.json()


def update_task(task_id, title=None, description=None, completed=None):
    payload = {}
    if title is not None:
        payload["title"] = title
    if description is not None:
        payload["description"] = description
    if completed is not None:
        payload["completed"] = completed
    resp = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=payload,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"Task update failed: {resp.status_code} {resp.text}"
    return resp.json()


def get_task(task_id):
    resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"Task retrieval failed: {resp.status_code} {resp.text}"
    return resp.json()


def delete_task(task_id):
    resp = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=TIMEOUT,
    )
    assert resp.status_code == 204, f"Task deletion failed: {resp.status_code} {resp.text}"


@pytest.mark.timeout(60)
def test_put_idempotent_behavior():
    """
    Test that repeated PUT with the same body results in the same terminal state.
    """
    # Create a new task
    created = create_task(
        title="Test Task",
        description="Initial description",
        completed=False,
    )
    task_id = created["id"]
    try:
        # First PUT with a specific update
        first_put = update_task(
            task_id,
            title="Updated Title",
            description="Updated description",
            completed=True,
        )
        # Verify that the response contains the expected fields
        assert first_put["id"] == task_id
        assert first_put["title"] == "Updated Title"
        assert first_put["description"] == "Updated description"
        assert first_put["completed"] is True

        # Second PUT with the same body
        second_put = update_task(
            task_id,
            title="Updated Title",
            description="Updated description",
            completed=True,
        )

        # The terminal state after the second PUT should be identical to the first PUT
        assert first_put == second_put, "Repeated PUT produced a different state"

        # Additionally, a GET after the second PUT should match the PUT response
        get_after_second = get_task(task_id)
        assert get_after_second == second_put, "GET after second PUT does not match terminal state"

    finally:
        # Clean up: delete the task
        delete_task(task_id)
