import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TASKS_ENDPOINT = f"{BASE_URL}/tasks/"
TIMEOUT = 20  # seconds


def _get_tasks(params=None):
    """Helper to GET /tasks/ with optional query parameters."""
    response = requests.get(TASKS_ENDPOINT, params=params, timeout=TIMEOUT)
    # The OpenAPI spec does not document response codes, but a successful call should be 2xx.
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"
    # The endpoint must return JSON; if not, this is a defect.
    try:
        data = response.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")
    return data


def test_get_tasks_returns_json_array():
    """The system shall respond to GET /tasks/ with a JSON array of all tasks."""
    data = _get_tasks()
    assert isinstance(data, list), f"Expected JSON array (list), got {type(data)}"


@pytest.mark.parametrize(
    "skip, limit",
    [
        (0, 5),                     # typical case within bounds
        (2, 3),                     # skip and limit within total size
        (0, 0),                     # limit zero should return empty list
        (10, 5),                    # skip beyond typical small dataset
        (0, 1000),                  # limit larger than total size
    ],
)
def test_get_tasks_skip_limit_behavior(skip, limit):
    """
    The system shall honour optional `skip` and `limit` query parameters.
    """
    # Get the full list first to have a reference for slicing.
    full_list = _get_tasks()
    total = len(full_list)

    # Build query parameters; omit if None to let the server use defaults.
    params = {"skip": skip, "limit": limit}
    sliced = _get_tasks(params=params)

    # Expected slice according to requirement semantics:
    #   - skip items from the start,
    #   - then return up to `limit` items.
    # If `limit` is zero, the result should be empty.
    if limit == 0:
        expected = []
    else:
        start = min(skip, total)
        end = start + limit if limit is not None else total
        expected = full_list[start:end]

    # Assert the response is a JSON array.
    assert isinstance(sliced, list), f"Expected JSON array, got {type(sliced)}"

    # Assert length matches expectation.
    assert len(sliced) == len(expected), (
        f"Expected {len(expected)} items for skip={skip}, limit={limit}, got {len(sliced)}"
    )

    # If there is at least one element, compare the actual items to the expected slice.
    # This assumes the service returns tasks in a deterministic order.
    # If ordering is not guaranteed, this comparison may be unreliable.
    if expected:
        assert sliced == expected, (
            f"Slice mismatch for skip={skip}, limit={limit}. "
            f"Expected {expected}, got {sliced}"
        )
    else:
        # When expected is empty, ensure the response is also empty.
        assert sliced == [], f"Expected empty list for skip={skip}, limit={limit}"
