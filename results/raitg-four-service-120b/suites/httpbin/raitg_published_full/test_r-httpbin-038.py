from httpbin.core import app

def test_cors_header_present_and_exact_on_get():
    client = app.test_client()
    r = client.get('/get')
    assert r.status_code == 200
    acao = r.headers.get('Access-Control-Allow-Origin')
    assert acao is not None, 'Access-Control-Allow-Origin header missing'
    assert acao == '*', f'Expected "*" but got "{acao}"'
from httpbin.core import app

def test_cors_header_present_and_exact_on_post():
    client = app.test_client()
    r = client.post('/post', data={'key': 'value'})
    assert r.status_code == 200
    acao = r.headers.get('Access-Control-Allow-Origin')
    assert acao is not None, 'Access-Control-Allow-Origin header missing on POST'
    assert acao == '*', f'Expected "*" but got "{acao}"'
from httpbin.core import app

def test_cors_header_present_and_exact_on_delete():
    client = app.test_client()
    r = client.delete('/delete')
    assert r.status_code == 200
    acao = r.headers.get('Access-Control-Allow-Origin')
    assert acao is not None, 'Access-Control-Allow-Origin header missing on DELETE'
    assert acao == '*', f'Expected "*" but got "{acao}"'
from httpbin.core import app

def test_cors_header_exact_value_not_null_or_empty():
    client = app.test_client()
    r = client.get('/headers')
    assert r.status_code == 200
    acao = r.headers.get('Access-Control-Allow-Origin')
    assert acao is not None
    assert acao != ''
    assert acao != 'null'
    assert acao != 'undefined'
    assert acao == '*'
from httpbin.core import app

def test_cors_header_present_on_4xx_response():
    client = app.test_client()
    r = client.get('/status/404')
    assert r.status_code == 404
    acao = r.headers.get('Access-Control-Allow-Origin')
    assert acao is not None, 'Access-Control-Allow-Origin missing on 4xx response'
    assert acao == '*', f'Expected "*" on 4xx but got "{acao}"'
from httpbin.core import app

def test_cors_header_method_agnostic_put_patch():
    client = app.test_client()
    r_put = client.put('/put')
    assert r_put.status_code == 200
    acao_put = r_put.headers.get('Access-Control-Allow-Origin')
    assert acao_put is not None, 'Missing ACAO on PUT'
    assert acao_put == '*', f'PUT: expected "*" got "{acao_put}"'
    r_patch = client.patch('/patch')
    assert r_patch.status_code == 200
    acao_patch = r_patch.headers.get('Access-Control-Allow-Origin')
    assert acao_patch is not None, 'Missing ACAO on PATCH'
    assert acao_patch == '*', f'PATCH: expected "*" got "{acao_patch}"'
from httpbin.core import app

def test_cors_header_present_on_5xx_response():
    client = app.test_client()
    r = client.get('/status/500')
    assert r.status_code == 500
    acao = r.headers.get('Access-Control-Allow-Origin')
    assert acao is not None, 'Access-Control-Allow-Origin missing on 5xx response'
    assert acao == '*', f'Expected "*" on 5xx but got "{acao}"'
from httpbin.core import app

def test_cors_header_present_on_cookies_endpoint():
    client = app.test_client()
    r = client.get('/cookies')
    assert r.status_code == 200
    acao = r.headers.get('Access-Control-Allow-Origin')
    assert acao is not None, 'Access-Control-Allow-Origin missing on /cookies'
    assert acao == '*', f'Expected "*" but got "{acao}"'
