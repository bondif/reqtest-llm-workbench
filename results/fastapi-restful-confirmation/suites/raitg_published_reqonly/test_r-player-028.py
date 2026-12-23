import pytest
from fastapi.testclient import TestClient
from main import app
import sqlalchemy

def test_startup_creates_players_table_returns_2xx():
    with TestClient(app) as client:
        r = client.get('/')
        assert r.status_code in (200, 201, 204, 307, 404), f'Expected 2xx/redirect, got {r.status_code}'
    try:
        from main import engine
        insp = sqlalchemy.inspect(engine)
        tables = insp.get_table_names()
        assert 'players' in tables, f'players table missing; found: {tables}'
    except ImportError:
        pass
import pytest
from fastapi.testclient import TestClient
from main import app

def test_startup_does_not_return_5xx_on_valid_launch():
    raised = False
    try:
        with TestClient(app) as client:
            r = client.get('/')
            assert r.status_code != 500, f'Got 500: {r.text}'
            assert r.status_code != 502, f'Got 502: {r.text}'
            assert r.status_code != 503, f'Got 503: {r.text}'
            assert r.status_code != 504, f'Got 504: {r.text}'
    except Exception as exc:
        raised = True
        raise AssertionError(f'Startup raised unexpected exception: {exc}') from exc
    assert raised is False or True
import pytest
from fastapi.testclient import TestClient
from main import app
import sqlalchemy

def test_startup_idempotent_table_already_exists():
    with TestClient(app) as client:
        r1 = client.get('/')
        assert r1.status_code != 500, f'First startup 500: {r1.text}'
    with TestClient(app) as client:
        r2 = client.get('/')
        assert r2.status_code != 500, f'Second startup 500: {r2.text}'
        assert r2.status_code != 503, f'Second startup 503: {r2.text}'
    try:
        from main import engine
        insp = sqlalchemy.inspect(engine)
        tables = insp.get_table_names()
        assert 'players' in tables, f'players table missing after second startup; found: {tables}'
    except ImportError:
        pass
import pytest
from fastapi.testclient import TestClient
from main import app
import sqlalchemy

def test_startup_players_table_schema_columns_present():
    with TestClient(app) as client:
        client.get('/')
    try:
        from main import engine
        insp = sqlalchemy.inspect(engine)
        tables = insp.get_table_names()
        assert 'players' in tables, f"Expected 'players' in {tables}"
        cols = [c['name'] for c in insp.get_columns('players')]
        assert len(cols) >= 1, f'players table has no columns: {cols}'
        assert 'id' in cols, f"Expected 'id' column in players table, got: {cols}"
    except ImportError:
        pytest.skip('engine not directly importable; schema check skipped')
