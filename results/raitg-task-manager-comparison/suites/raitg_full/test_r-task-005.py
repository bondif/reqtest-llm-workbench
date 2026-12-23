from app import get_tasks

# Ensure there are at least 8 tasks
all_tasks = get_tasks()
assert len(all_tasks) >= 8, f"Not enough tasks for test, found {len(all_tasks)}"

# Execute the pagination request
result = get_tasks(skip=5, limit=3)

# Verify the result type and size
assert isinstance(result, list), "Result is not a list"
assert len(result) <= 3, f"Returned more than limit: {len(result)}"

# Verify that the first returned task is the 6th original
assert result[0] == all_tasks[5], "First returned task does not match expected"


from app import get_tasks

try:
    get_tasks(skip=-1, limit=5)
except ValueError:
    assert True
else:
    assert False, "Expected ValueError for negative skip"


from app import get_tasks

# Determine total number of tasks
total = len(get_tasks())

# Execute the pagination request with skip equal to total
result = get_tasks(skip=total, limit=5)

# Verify the result type and that it is empty
assert isinstance(result, list), "Result is not a list"
assert len(result) == 0, f"Expected empty list, got {len(result)} items"
