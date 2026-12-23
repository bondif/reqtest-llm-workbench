from httpbin.core import app
client = app.test_client()

def test_get_origin_uses_remote_addr_when_no_xff():
    r = client.get('/get')
    assert r.status_code == 200
    data = r.get_json()
    assert 'origin' in data
    assert data['origin'] == '127.0.0.1'
from httpbin.core import app
client = app.test_client()

def test_get_origin_uses_xff_when_present():
    r = client.get('/get', headers={'X-Forwarded-For': '203.0.113.42'})
    assert r.status_code == 200
    data = r.get_json()
    assert 'origin' in data
    assert data['origin'] == '203.0.113.42'
    assert data['origin'] != '127.0.0.1'
from httpbin.core import app
client = app.test_client()

def test_post_origin_uses_xff_when_present():
    r = client.post('/post', headers={'X-Forwarded-For': '198.51.100.7'})
    assert r.status_code == 200
    data = r.get_json()
    assert 'origin' in data
    assert data['origin'] == '198.51.100.7'
from httpbin.core import app
client = app.test_client()

def test_put_patch_delete_origin_field_present():
    r = client.put('/put', headers={'X-Forwarded-For': '10.0.0.1'})
    assert r.status_code == 200
    assert r.get_json()['origin'] == '10.0.0.1'
    r = client.patch('/patch', headers={'X-Forwarded-For': '10.0.0.2'})
    assert r.status_code == 200
    assert r.get_json()['origin'] == '10.0.0.2'
    r = client.delete('/delete', headers={'X-Forwarded-For': '10.0.0.3'})
    assert r.status_code == 200
    assert r.get_json()['origin'] == '10.0.0.3'
from httpbin.core import app
client = app.test_client()

def test_origin_field_absent_without_xff_uses_loopback():
    r = client.get('/get')
    assert r.status_code == 200
    data = r.get_json()
    assert data.get('origin') is not None
    assert data['origin'] != ''
    assert data['origin'] == '127.0.0.1'
    assert data['origin'] != '0.0.0.0'
from httpbin.core import app
client = app.test_client()

def test_origin_xff_multi_ip_chain_boundary():
    xff = '1.2.3.4, 5.6.7.8, 9.10.11.12'
    r = client.get('/get', headers={'X-Forwarded-For': xff})
    assert r.status_code == 200
    data = r.get_json()
    assert 'origin' in data
    assert data['origin'] == xff
    assert data['origin'] != '1.2.3.4'
    assert data['origin'] != '9.10.11.12'
from httpbin.core import app
client = app.test_client()

def test_origin_xff_empty_string_boundary():
    r = client.get('/get', headers={'X-Forwarded-For': ''})
    assert r.status_code == 200
    data = r.get_json()
    assert 'origin' in data
    assert data['origin'] == ''
from httpbin.core import app
client = app.test_client()

def test_origin_field_key_exact_name():
    r = client.get('/get')
    assert r.status_code == 200
    data = r.get_json()
    assert 'origin' in data
    assert 'ip' not in data
    assert 'remote_addr' not in data
    assert 'Origin' not in data
    assert isinstance(data['origin'], str)
from httpbin.core import app
client = app.test_client()

def test_xff_takes_precedence_over_remote_addr_decision_table():
    r1 = client.post('/post', headers={'X-Forwarded-For': '172.16.0.99'})
    assert r1.status_code == 200
    d1 = r1.get_json()
    assert d1['origin'] == '172.16.0.99'
    assert d1['origin'] != '127.0.0.1'
    r2 = client.post('/post')
    assert r2.status_code == 200
    d2 = r2.get_json()
    assert d2['origin'] == '127.0.0.1'
    assert d2['origin'] != '172.16.0.99'
from httpbin.core import app
client = app.test_client()

def test_all_echo_endpoints_have_origin_no_xff():
    endpoints = [('GET', '/get'), ('POST', '/post'), ('PUT', '/put'), ('PATCH', '/patch'), ('DELETE', '/delete')]
    for method, path in endpoints:
        r = client.open(path, method=method)
        assert r.status_code == 200, f'{method} {path} status={r.status_code}'
        data = r.get_json()
        assert 'origin' in data, f"{method} {path} missing 'origin'"
        assert data['origin'] == '127.0.0.1', f"{method} {path} origin={data['origin']!r}"
