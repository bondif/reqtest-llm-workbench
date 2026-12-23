from httpbin.core import app
client = app.test_client()

def test_get_content_length_equals_body_byte_length():
    r = client.get('/get')
    assert r.status_code == 200
    assert 'Content-Length' in r.headers
    cl = int(r.headers['Content-Length'])
    body_len = len(r.data)
    assert cl == body_len
    assert cl > 0
from httpbin.core import app
import json
client = app.test_client()

def test_post_content_length_equals_body_byte_length():
    payload = json.dumps({'key': 'value'})
    r = client.post('/post', data=payload, content_type='application/json')
    assert r.status_code == 200
    assert 'Content-Length' in r.headers
    cl = int(r.headers['Content-Length'])
    body_len = len(r.data)
    assert cl == body_len
    assert cl > 0
from httpbin.core import app
import json
client = app.test_client()

def test_put_content_length_equals_body_byte_length():
    payload = json.dumps({'update': 'data'})
    r = client.put('/put', data=payload, content_type='application/json')
    assert r.status_code == 200
    assert 'Content-Length' in r.headers
    cl = int(r.headers['Content-Length'])
    body_len = len(r.data)
    assert cl == body_len
    assert cl > 0
from httpbin.core import app
client = app.test_client()

def test_patch_content_length_equals_body_byte_length():
    r = client.patch('/patch', data={'field': 'val'}, content_type='application/x-www-form-urlencoded')
    assert r.status_code == 200
    assert 'Content-Length' in r.headers
    cl = int(r.headers['Content-Length'])
    body_len = len(r.data)
    assert cl == body_len
    assert cl > 0
from httpbin.core import app
client = app.test_client()

def test_delete_content_length_equals_body_byte_length():
    r = client.delete('/delete')
    assert r.status_code == 200
    assert 'Content-Length' in r.headers
    cl = int(r.headers['Content-Length'])
    body_len = len(r.data)
    assert cl == body_len
    assert cl > 0
from httpbin.core import app
client = app.test_client()

def test_content_length_not_off_by_one_get():
    r = client.get('/get')
    assert r.status_code == 200
    body_len = len(r.data)
    cl = int(r.headers['Content-Length'])
    assert cl == body_len
    assert cl != body_len - 1
    assert cl != body_len + 1
from httpbin.core import app
client = app.test_client()

def test_content_length_with_query_params_changes_body():
    r_plain = client.get('/get')
    r_params = client.get('/get?foo=bar&baz=qux')
    assert r_plain.status_code == 200
    assert r_params.status_code == 200
    cl_plain = int(r_plain.headers['Content-Length'])
    cl_params = int(r_params.headers['Content-Length'])
    assert cl_plain == len(r_plain.data)
    assert cl_params == len(r_params.data)
    assert cl_params > cl_plain
from httpbin.core import app
client = app.test_client()

def test_post_wrong_method_on_get_endpoint_returns_405():
    r = client.post('/get', data='body')
    assert r.status_code == 405
    assert r.status_code != 200
from httpbin.core import app
client = app.test_client()

def test_get_wrong_method_on_post_endpoint_returns_405():
    r = client.get('/post')
    assert r.status_code == 405
    assert r.status_code != 200
from httpbin.core import app
client = app.test_client()

def test_content_length_is_integer_string_not_empty():
    responses = [client.get('/get'), client.post('/post'), client.put('/put'), client.patch('/patch'), client.delete('/delete')]
    for r in responses:
        assert r.status_code == 200
        assert 'Content-Length' in r.headers
        cl_str = r.headers['Content-Length']
        assert cl_str != ''
        cl = int(cl_str)
        assert cl > 0
        assert cl == len(r.data)
from httpbin.core import app
import json
client = app.test_client()

def test_post_large_json_body_content_length_exact():
    large_value = 'x' * 1000
    payload = json.dumps({'data': large_value})
    r = client.post('/post', data=payload, content_type='application/json')
    assert r.status_code == 200
    assert 'Content-Length' in r.headers
    cl = int(r.headers['Content-Length'])
    body_len = len(r.data)
    assert cl == body_len
    assert cl != body_len - 1
    assert cl != body_len + 1
    assert cl > 1000
from httpbin.core import app
import json
client = app.test_client()

def test_delete_with_body_content_length_exact():
    payload = json.dumps({'remove': 'item'})
    r = client.delete('/delete', data=payload, content_type='application/json')
    assert r.status_code == 200
    assert 'Content-Length' in r.headers
    cl = int(r.headers['Content-Length'])
    body_len = len(r.data)
    assert cl == body_len
    assert cl > 0
from httpbin.core import app
client = app.test_client()

def test_content_length_header_name_case_insensitive_present():
    r = client.get('/get')
    assert r.status_code == 200
    headers_lower = {k.lower(): v for k, v in r.headers.items()}
    assert 'content-length' in headers_lower
    cl = int(headers_lower['content-length'])
    body_len = len(r.data)
    assert cl == body_len
    assert cl > 0
