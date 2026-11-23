from httpbin.core import app
client = app.test_client()

def test_valid_integer_status_code_returns_correct_status():
    r = client.get('/status/200')
    assert r.status_code == 200
from httpbin.core import app
client = app.test_client()

def test_alphabetic_code_returns_400():
    r = client.get('/status/abc')
    assert r.status_code == 400
    assert b'Invalid status code' in r.data
from httpbin.core import app
client = app.test_client()

def test_mixed_alphanumeric_code_returns_400():
    r = client.get('/status/2xx')
    assert r.status_code == 400
    assert b'Invalid status code' in r.data
from httpbin.core import app
client = app.test_client()

def test_special_character_code_returns_400():
    r = client.get('/status/!@#')
    assert r.status_code == 400
    assert b'Invalid status code' in r.data
from httpbin.core import app
client = app.test_client()

def test_comma_list_with_invalid_entry_returns_400():
    r = client.get('/status/200,abc')
    assert r.status_code == 400
    assert b'Invalid status code' in r.data
from httpbin.core import app
client = app.test_client()

def test_valid_404_code_returns_404_not_400():
    r = client.get('/status/404')
    assert r.status_code == 404
    assert r.status_code != 400
from httpbin.core import app
client = app.test_client()

def test_response_body_exact_text_for_invalid_code():
    r = client.get('/status/xyz')
    assert r.status_code == 400
    assert r.data == b'Invalid status code'
from httpbin.core import app
client = app.test_client()

def test_boundary_single_digit_valid_integer_not_rejected():
    r = client.get('/status/200')
    assert r.status_code != 400
    assert r.status_code == 200
