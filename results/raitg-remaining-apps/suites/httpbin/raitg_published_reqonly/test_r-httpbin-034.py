from httpbin.core import app as flask_app
import json

def test_get_origin_uses_remote_addr_when_no_xff():
    client = flask_app.test_client()
    r = client.get('/get')
    assert r.status_code == 200
    data = json.loads(r.data)
    assert 'origin' in data
    assert data['origin'] == '127.0.0.1'
from httpbin.core import app as flask_app
import json

def test_get_origin_uses_xff_when_present():
    client = flask_app.test_client()
    r = client.get('/get', headers={'X-Forwarded-For': '203.0.113.42'})
    assert r.status_code == 200
    data = json.loads(r.data)
    assert 'origin' in data
    assert data['origin'] == '203.0.113.42'
from httpbin.core import app as flask_app
import json

def test_origin_xff_takes_priority_over_remote_addr():
    client = flask_app.test_client()
    r = client.get('/get', headers={'X-Forwarded-For': '198.51.100.7'})
    assert r.status_code == 200
    data = json.loads(r.data)
    assert data['origin'] == '198.51.100.7'
    assert data['origin'] != '127.0.0.1'
from httpbin.core import app as flask_app
import json

def test_origin_present_on_all_echo_endpoints():
    client = flask_app.test_client()
    xff = '192.0.2.55'
    headers = {'X-Forwarded-For': xff}
    endpoints = [('GET', '/get'), ('POST', '/post'), ('PUT', '/put'), ('PATCH', '/patch'), ('DELETE', '/delete')]
    for method, path in endpoints:
        r = client.open(path, method=method, headers=headers)
        assert r.status_code == 200, f'{method} {path} status={r.status_code}'
        data = json.loads(r.data)
        assert 'origin' in data, f'{method} {path} missing origin'
        assert data['origin'] == xff, f"{method} {path} origin={data['origin']}"
from httpbin.core import app as flask_app
import json

def test_origin_boundary_multiple_xff_ips():
    client = flask_app.test_client()
    xff = '10.0.0.1, 10.0.0.2, 10.0.0.3'
    r = client.get('/get', headers={'X-Forwarded-For': xff})
    assert r.status_code == 200
    data = json.loads(r.data)
    assert 'origin' in data
    assert data['origin'] == xff
from httpbin.core import app as flask_app
import json

def test_origin_no_xff_all_methods_use_remote_addr():
    client = flask_app.test_client()
    endpoints = [('POST', '/post'), ('PUT', '/put'), ('PATCH', '/patch'), ('DELETE', '/delete')]
    for method, path in endpoints:
        r = client.open(path, method=method)
        assert r.status_code == 200, f'{method} {path} status={r.status_code}'
        data = json.loads(r.data)
        assert 'origin' in data, f'{method} {path} missing origin'
        assert data['origin'] == '127.0.0.1', f"{method} {path} origin={data['origin']}"
from httpbin.core import app as flask_app
import json

def test_origin_field_name_exact_key():
    client = flask_app.test_client()
    r = client.get('/get')
    assert r.status_code == 200
    data = json.loads(r.data)
    assert 'origin' in data
    assert 'Origin' not in data
    assert 'ip' not in data
    assert 'client_ip' not in data
    assert 'remote_addr' not in data
    assert isinstance(data['origin'], str)
    assert len(data['origin']) > 0
from httpbin.core import app as flask_app
import json

def test_origin_boundary_single_char_xff():
    client = flask_app.test_client()
    r = client.get('/get', headers={'X-Forwarded-For': '1.1.1.1'})
    assert r.status_code == 200
    data = json.loads(r.data)
    assert 'origin' in data
    assert data['origin'] == '1.1.1.1'
    assert data['origin'] != '127.0.0.1'
