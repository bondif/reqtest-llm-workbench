from httpbin.core import app
client = app.test_client()

def test_valid_status_code_returns_200():
    r = client.get('/status/200')
    assert r.status_code == 200


from httpbin.core import app
client = app.test_client()

def test_alphabetic_status_code_returns_400():
    r = client.get('/status/abc')
    assert r.status_code == 400


from httpbin.core import app
client = app.test_client()

def test_mixed_alphanumeric_status_code_returns_400():
    r = client.get('/status/4xx')
    assert r.status_code == 400


from httpbin.core import app
client = app.test_client()

def test_numeric_string_with_leading_zeros_accepted_or_rejected():
    r = client.get('/status/0200')
    assert r.status_code in (200, 400), (
        f"Expected 200 or 400 for leading-zero code, got {r.status_code}"
    )
    # Strengthen: whatever the app decides, it must not return a 5xx
    assert r.status_code != 500
    assert r.status_code != 404


from httpbin.core import app
client = app.test_client()

def test_empty_status_segment_not_found():
    r = client.get('/status/')
    # Empty segment should never yield a successful 2xx response
    assert r.status_code != 200
    assert r.status_code in (400, 404), (
        f"Expected 400 or 404 for empty segment, got {r.status_code}"
    )


from httpbin.core import app
client = app.test_client()

def test_special_characters_status_code_returns_400():
    r = client.get('/status/%21%40%23')
    assert r.status_code != 200
    assert r.status_code != 500
    assert r.status_code in (400, 404), (
        f"Expected 400 or 404 for special-char segment, got {r.status_code}"
    )
