import re
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _get_index_page():
    """Fetch the index page with a finite timeout."""
    response = requests.get(f"{BASE_URL}/", timeout=TIMEOUT)
    # Accept any documented successful 2xx code (none documented, so accept any 2xx)
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"
    return response.text


def _extract_posts(html: str):
    """
    Attempt to extract individual post blocks from the HTML.

    The exact markup for a post is not documented in the OpenAPI spec,
    so this function uses a best‑effort heuristic:
      * Look for <div class="post">...</div> blocks.
      * If none are found, treat the whole page as a single post.

    Returns a list of HTML snippets, each representing a post.
    """
    post_blocks = re.findall(r'<div[^>]*class=["\']?post["\']?[^>]*>(.*?)</div>', html, re.DOTALL | re.IGNORECASE)
    if not post_blocks:
        # Uncertainty: the page may not use <div class="post"> for posts.
        # Fallback to treating the entire page as a single post.
        post_blocks = [html]
    return post_blocks


def _contains_username(post_html: str):
    """
    Determine whether a post snippet contains an author's username.

    The specification does not define how a username is rendered.
    This heuristic looks for common patterns such as:
      * author: username
      * Author - username
      * <span class="author">username</span>
    Returns True if a plausible username is found, False otherwise.
    """
    # Pattern: "author: someword" (case‑insensitive)
    if re.search(r'author\s*[:\-]\s*\w+', post_html, re.IGNORECASE):
        return True
    # Pattern: class="author">username<
    if re.search(r'class=["\']author["\']\s*>\s*\w+', post_html, re.IGNORECASE):
        return True
    # Generic pattern: @username (e.g., @john)
    if re.search(r'@\w+', post_html):
        return True
    return False


def test_index_shows_author_username():
    """
    Requirement: The system shall render the author's username alongside each post on the index page.
    """
    html = _get_index_page()
    posts = _extract_posts(html)

    # Assert that at least one post is present; otherwise the requirement cannot be evaluated.
    assert posts, "No posts were found on the index page."

    for idx, post_html in enumerate(posts, start=1):
        assert _contains_username(post_html), (
            f"Post #{idx} does not appear to contain an author's username. "
            "The exact rendering format is not documented, so this check uses a heuristic."
        )
