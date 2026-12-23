import uuid
import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds


@pytest.fixture(scope="module")
def created_tasks():
    """
    Create a set of tasks that will be used in the tests.
    The fixture returns a list of the created task dictionaries.
    """
    tasks = []
    for i in range(3):
        task_data = {
            "title": f"test task {uuid.uuid4()}",
            "description": f"Description {i}",
            "completed": False,
        }
        response = requests.post(
            f"{BASE_URL}/tasks/",
            json=task_data,
            timeout=TIMEOUT,
        )
        assert response.status_code == 201, f"POST /tasks/ failed: {response.text}"
        created_task = response.json()
        # Basic validation of the returned task structure
        assert isinstance(created_task, dict)
        assert "id" in created_task and isinstance(created_task["id"], int)
        assert "created_at" in created_task and isinstance(created_task["created_at"], str)
        tasks.append(created_task)
    yield tasks
    # Optional cleanup: delete created tasks
    for task in tasks:
        requests.delete(f"{BASE_URL}/tasks/{task['id']}", timeout=TIMEOUT)


def test_get_tasks_default(created_tasks):
    """
    The system shall respond to GET /tasks/ with a JSON array of all tasks.
    """
    response = requests.get(f"{BASE_URL}/tasks/", timeout=TIMEOUT)
    assert response.status_code == 200, f"GET /tasks/ failed: {response.text}"
    assert "application/json" in response.headers.get("Content-Type", ""), \
        f"Unexpected Content-Type: {response.headers.get('Content-Type')}"
    tasks = response.json()
    assert isinstance(tasks, list), f"Response is not a list: {tasks}"
    # The default should return all created tasks
    assert len(tasks) == len(created_tasks), f"Expected {len(created_tasks)} tasks, got {len(tasks)}"
    # Verify that the returned tasks match the created ones (order preserved)
    for created, returned in zip(created_tasks, tasks):
        assert created["id"] == returned["id"], f"Task ID mismatch: {created['id']} vs {returned['id']}"


@pytest.mark.parametrize(
    "skip,limit,expected_ids",
    [
        (0, None, None),  # default, all tasks
        (1, 1, None),     # skip one, limit one
        (2, 5, None),     # skip two, limit five
        (3, None, None),  # skip all, expect empty
        (None, 2, None),  # limit two
    ],
)
def test_get_tasks_skip_limit(created_tasks, skip, limit, expected_ids):
    """
    The system shall honour optional skip and limit query parameters.
    """
    params = {}
    if skip is not None:
        params["skip"] = skip
    if limit is not None:
        params["limit"] = limit

    response = requests.get(f"{BASE_URL}/tasks/", params=params, timeout=TIMEOUT)
    assert response.status_code == 200, f"GET /tasks/ with params {params} failed: {response.text}"
    tasks = response.json()
    assert isinstance(tasks, list), f"Response is not a list: {tasks}"

    # Determine expected number of tasks
    total = len(created_tasks)
    start = skip if skip is not None else 0
    end = start + limit if limit is not None else total
    expected_count = max(0, min(total - start, limit if limit is not None else total - start))
    assert len(tasks) == expected_count, (
        f"Expected {expected_count} tasks with params {params}, got {len(tasks)}"
    )

    # Verify that the returned tasks are the correct slice of created tasks
    expected_slice = created_tasks[start:end]
    for expected_task, returned_task in zip(expected_slice, tasks):
        assert expected_task["id"] == returned_task["id"], (
            f"Task ID mismatch: expected {expected_task['id']}, got {returned_task['id']}"
        )
        assert expected_task["title"] == returned_task["title"], (
            f"Task title mismatch: expected {expected_task['title']}, got {returned_task['title']}"
        )
        # Additional fields can be checked if desired
        assert expected_task["description"] == returned_task["description"]
        assert expected_task["completed"] == returned_task["completed"]
        assert expected_task["created_at"] == returned_task["created_at"]
        # updated_at may be null or a string; no strict check here

# Note: The tests above focus on the documented behavior of GET /tasks/.
# They do not assert on undocumented behavior such as ordering guarantees
# beyond the order returned by the service, nor do they test validation
# errors for non-integer skip/limit values, as those are not specified
# in the requirement.
