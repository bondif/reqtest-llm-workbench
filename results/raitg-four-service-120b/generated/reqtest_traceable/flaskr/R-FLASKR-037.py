import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def is_success_status(code: int) -> bool:
    """Return True for any documented 2xx status code."""
    return 200 <= code < 300


def test_index_shows_no_posts_when_table_is_empty():
    """
    Requirement: The system shall render the index page with 'No posts' or empty state when the post table is empty.
    """
    # NOTE: The OpenAPI spec is empty, so we cannot verify the exact success code.
    # We accept any 2xx response as a successful rendering of the index page.
    response = requests.get(f"{BASE_URL}/", timeout=TIMEOUT)

    # Assert that the request succeeded with a 2xx status code.
    assert is_success_status(response.status_code), f"Unexpected status code: {response.status_code}"

    # The page should indicate an empty post list.
    # The requirement mentions the literal text 'No posts' or an equivalent empty state.
    # We check for the exact phrase (case‑sensitive) and also a case‑insensitive variant.
    page_content = response.text
    assert (
        "No posts" in page_content or "no posts" in page_content.lower()
    ), "Index page does not display an empty‑state message such as 'No posts'"

    # Additional sanity check: ensure that typical post markers are absent.
    # This is not part of the requirement but helps confirm the empty condition.
    # If the service uses a different marker for posts, this assertion may need adjustment.
    assert "post-title" not in page_content.lower(), "Unexpected post content found on empty index page"
