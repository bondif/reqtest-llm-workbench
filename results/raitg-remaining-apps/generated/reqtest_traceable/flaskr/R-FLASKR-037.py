import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_index_shows_no_posts_when_empty():
    """
    Verify that the index page displays an empty state indicator when there are no posts.
    The test assumes that the database is empty at the start of the test run.
    """
    url = f"{BASE_URL}/"
    response = requests.get(url, timeout=20)

    # Assert that the request succeeded with any 2xx status code
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # The requirement specifies that the page should render 'No posts' or an empty state.
    # We check for the presence of the string 'No posts' in the response body.
    assert "No posts" in response.text, "Index page does not display 'No posts' when the post table is empty."

    # If the page contains any other indication of posts (e.g., a post title), the test should fail.
    # This is a safety check to ensure the empty state is truly present.
    # Note: The exact format of post listings is not defined in the specification, so we only
    # check for the absence of a generic post title placeholder.
    assert "post-title" not in response.text.lower(), "Index page incorrectly displays post titles when the table is empty."
