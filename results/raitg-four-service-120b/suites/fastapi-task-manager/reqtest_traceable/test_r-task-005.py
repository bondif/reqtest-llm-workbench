import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def get_tasks(params=None):
    """Helper to GET /tasks/ with optional query parameters."""
    return requests.get(f"{BASE_URL}/tasks/", params=params, timeout=TIMEOUT)


def test_tasks_skip_and_limit_behavior():
    """
    Verify that when both `skip` and `limit` query parameters are supplied,
    the endpoint skips the first `skip` items and returns at most `limit` items.
    """

    # Step 1: Retrieve the full list of tasks without pagination.
    resp_full = get_tasks()
    # The OpenAPI spec does not document response codes, so we accept any 2xx status.
    assert 200 <= resp_full.status_code < 300, f"Unexpected status code {resp_full.status_code}"
    full_list = resp_full.json()
    assert isinstance(full_list, list), "Expected JSON array for task list"

    # Ensure we have enough items to meaningfully test skip/limit.
    # If not enough items are present, we cannot assert the behavior reliably.
    if len(full_list) < 3:
        pytest.skip(
            "Insufficient tasks to test skip/limit behavior (need at least 3, got %d)." % len(full_list)
        )
        return  # pragma: no cover

    # Define test parameters.
    skip = 1
    limit = 2

    # Step 2: Retrieve tasks with skip and limit applied.
    resp_paginated = get_tasks(params={"skip": skip, "limit": limit})
    assert 200 <= resp_paginated.status_code < 300, f"Unexpected status code {resp_paginated.status_code}"
    paginated_list = resp_paginated.json()
    assert isinstance(paginated_list, list), "Expected JSON array for paginated task list"

    # Step 3: Assert that the number of returned items does not exceed the limit.
    assert len(paginated_list) <= limit, (
        f"Returned {len(paginated_list)} items, which exceeds the limit of {limit}"
    )

    # Step 4: Assert that the returned items correspond to the expected slice of the full list.
    expected_slice = full_list[skip : skip + limit]
    assert paginated_list == expected_slice, (
        "Paginated result does not match expected slice after applying skip and limit.\n"
        f"Expected: {expected_slice}\nGot: {paginated_list}"
    )
