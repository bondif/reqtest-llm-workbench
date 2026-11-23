from httpbin.core import app
client = app.test_client()

def test_get_single_query_param_reflected_in_args():
    r = client.get('/get?foo=bar')
    assert r.status_code == 200
    body = r.get_json()
    assert 'args' in body
    assert body['args'] == {'foo': 'bar'}
    assert len(body['args']) == 1
from httpbin.core import app
client = app.test_client()

def test_get_multiple_query_params_all_reflected_in_args():
    r = client.get('/get?alpha=1&beta=2&gamma=3')
    assert r.status_code == 200
    body = r.get_json()
    assert body['args'] == {'alpha': '1', 'beta': '2', 'gamma': '3'}
    assert len(body['args']) == 3
from httpbin.core import app
client = app.test_client()

def test_get_no_query_params_yields_empty_args():
    r = client.get('/get')
    assert r.status_code == 200
    body = r.get_json()
    assert 'args' in body
    assert body['args'] == {}
    assert len(body['args']) == 0
from httpbin.core import app
client = app.test_client()

def test_get_single_char_key_and_value_boundary():
    r = client.get('/get?a=b')
    assert r.status_code == 200
    body = r.get_json()
    assert body['args'] == {'a': 'b'}
    assert len(body['args']) == 1
    assert body['args']['a'] == 'b'
from httpbin.core import app
client = app.test_client()

def test_get_url_encoded_special_chars_decoded_in_args():
    r = client.get('/get?msg=hello+world&sym=%21')
    assert r.status_code == 200
    body = r.get_json()
    assert 'args' in body
    assert body['args']['msg'] == 'hello world'
    assert body['args']['sym'] == '!'
    assert len(body['args']) == 2
from httpbin.core import app
client = app.test_client()

def test_get_repeated_key_produces_list_in_args():
    r = client.get('/get?color=red&color=blue')
    assert r.status_code == 200
    body = r.get_json()
    assert 'args' in body
    assert isinstance(body['args']['color'], list)
    assert body['args']['color'] == ['red', 'blue']
    assert len(body['args']) == 1
from httpbin.core import app
client = app.test_client()

def test_get_args_key_present_alongside_other_top_level_keys():
    r = client.get('/get?x=42')
    assert r.status_code == 200
    body = r.get_json()
    assert set(body.keys()) == {'url', 'args', 'headers', 'origin'}
    assert body['args'] == {'x': '42'}
    assert body['args']['x'] == '42'
from httpbin.core import app
client = app.test_client()

def test_get_empty_value_param_reflected_in_args():
    r = client.get('/get?empty=')
    assert r.status_code == 200
    body = r.get_json()
    assert 'args' in body
    assert 'empty' in body['args']
    assert body['args']['empty'] == ''
    assert body['args'] == {'empty': ''}
