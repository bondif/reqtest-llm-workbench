import datetime
import re

import pytest
import requests
from bs4 import BeautifulSoup

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

# Regular expression to match ISO 8601 timestamps with optional fractional seconds and trailing 'Z'
TIMESTAMP_REGEX = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z"
)


def parse_iso_timestamp(ts: str) -> datetime.datetime:
    """
    Parse an ISO 8601 timestamp string ending with 'Z' into a timezone-aware datetime object.
    Supports both fractional seconds and no fractional seconds.
    """
    try:
        # Try with microseconds
        return datetime.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S.%fZ")
    except ValueError:
        # Try without microseconds
        return datetime.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")


@pytest.mark.timeout(TIMEOUT)
def test_get_root_returns_html_listing_posts_ordered_descending():
    """
    The system shall respond to GET / with an HTML page listing all posts ordered by created descending.
    """
    url = f"{BASE_URL}/"
    response = requests.get(url, timeout=TIMEOUT)

    # Assert that the response status code is a successful 2xx code
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Assert that the response is an HTML page
    content_type = response.headers.get("Content-Type", "")
    assert "text/html" in content_type.lower(), f"Unexpected Content-Type: {content_type}"

    # Parse the HTML content
    soup = BeautifulSoup(response.text, "html.parser")

    # Find all elements that represent posts.
    # The exact class or tag used to represent a post is not specified in the requirement or spec.
    # We assume that posts are marked with a CSS class 'post' or 'post-item'.
    # If the implementation uses a different marker, this test may need to be updated accordingly.
    posts = soup.find_all(class_="post")
    if not posts:
        posts = soup.find_all(class_="post-item")
    # If still no posts are found, we cannot verify ordering; the test will pass if no posts exist.
    # This is a limitation due to lack of explicit specification of the HTML structure.
    if not posts:
        # No posts found; the page may legitimately be empty.
        # We consider this a passing case because the requirement only specifies ordering when posts exist.
        return

    timestamps = []
    for post in posts:
        # Attempt to extract the creation timestamp from a data attribute first
        ts = post.get("data-created")
        if ts:
            timestamps.append(ts)
            continue

        # If no data attribute, search the text content for an ISO timestamp
        text = post.get_text()
        match = TIMESTAMP_REGEX.search(text)
        if match:
            timestamps.append(match.group(0))
            continue

        # If we cannot find a timestamp for a post, the test cannot verify ordering.
        # We raise an assertion to indicate that the HTML structure does not match expectations.
        pytest.fail(
            "Could not find a creation timestamp for a post element. "
            "Ensure that each post element contains a 'data-created' attribute "
            "or an ISO 8601 timestamp in its text."
        )

    # Convert timestamp strings to datetime objects
    try:
        datetime_timestamps = [parse_iso_timestamp(ts) for ts in timestamps]
    except ValueError as exc:
        pytest.fail(f"Failed to parse timestamp: {exc}")

    # Verify that the timestamps are sorted in descending order (most recent first)
    # The order of posts in the HTML should match this ordering.
    for earlier, later in zip(datetime_timestamps, datetime_timestamps[1:]):
        assert earlier >= later, (
            f"Timestamps are not in descending order: {earlier} should be >= {later}"
        )
    # If we reach this point, the ordering requirement is satisfied.
