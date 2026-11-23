from httpbin.core import app
client = app.test_client()

def test_get_content_length_equals_body_byte_length():
    r = client.get('/get')
    assert r.status_code == 200
    assert 'Content-Length' in r.headers
    expected_length = len(r.data)
    actual_header = int(r.headers['Content-Length'])
    assert actual_header == expected_length
    assert actual_header > 0


import json
from httpbin.core import app
client = app.test_client()

def test_post_with_json_body_content_length_exact():
    payload = json.dumps({"key": "value", "number": 42})
    r = client.post(
        '/post',
        data=payload,
        content_type='application/json'
    )
    assert r.status_code == 200
    assert 'Content-Length' in r.headers
    expected_length = len(r.data)
    actual_header = int(r.headers['Content-Length'])
    assert actual_header == expected_length
    assert actual_header > 0


from httpbin.core import app
client = app.test_client()

def test_all_echo_endpoints_content_length_exact():
    cases = [
        ('GET',    '/get'),
        ('POST',   '/post'),
        ('PUT',    '/put'),
        ('PATCH',  '/patch'),
        ('DELETE', '/delete'),
    ]
    for method, path in cases:
        r = client.open(path, method=method)
        assert r.status_code == 200, f"{method} {path} status={r.status_code}"
        assert 'Content-Length' in r.headers, f"{method} {path} missing Content-Length"
        body_len = len(r.data)
        header_val = int(r.headers['Content-Length'])
        assert header_val == body_len, (
            f"{method} {path}: header={header_val} body={body_len}"
        )


from httpbin.core import app
client = app.test_client()

def test_content_length_header_must_not_be_absent():
    r = client.get('/get')
    assert r.status_code == 200
    header_val = r.headers.get('Content-Length')
    assert header_val is not None
    assert header_val != ''
    parsed = int(header_val)
    assert parsed >= 0
    assert parsed == len(r.data)


from httpbin.core import app
client = app.test_client()

def test_content_length_boundary_single_byte_off_by_one():
    r = client.post('/post', data='x', content_type='text/plain')
    assert r.status_code == 200
    assert 'Content-Length' in r.headers
    body_len = len(r.data)
    header_val = int(r.headers['Content-Length'])
    assert header_val == body_len
    assert header_val != body_len - 1
    assert header_val != body_len + 1


from httpbin.core import app
client = app.test_client()

def test_put_patch_delete_content_length_not_zero_and_exact():
    for method, path in [('PUT', '/put'), ('PATCH', '/patch'), ('DELETE', '/delete')]:
        r = client.open(path, method=method)
        assert r.status_code == 200, f"{method} {path} got {r.status_code}"
        assert 'Content-Length' in r.headers, f"{method} {path} missing header"
        body_len = len(r.data)
        header_val = int(r.headers['Content-Length'])
        assert header_val == body_len, f"{method} {path}: {header_val} != {body_len}"
        assert header_val > 0, f"{method} {path}: Content-Length must be > 0"
        assert header_val != 0
