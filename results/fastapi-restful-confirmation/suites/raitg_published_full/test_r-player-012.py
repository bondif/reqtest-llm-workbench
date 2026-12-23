from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from main import app
from databases.player_database import generate_async_session
from schemas.player_schema import Player
from uuid import uuid4

def test_put_existing_player_returns_204():
    mock_player = Player(id=uuid4(), first_name='Lionel', last_name='Messi', squad_number=10, position='Forward')

    async def mock_session_gen():
        session = AsyncMock()
        session.execute = AsyncMock(return_value=MagicMock(scalars=MagicMock(return_value=MagicMock(first=MagicMock(return_value=mock_player)))))
        session.commit = AsyncMock(return_value=None)
        session.rollback = AsyncMock(return_value=None)
        yield session
    app.dependency_overrides[generate_async_session] = mock_session_gen
    client = TestClient(app)
    body = {'firstName': 'Lionel', 'lastName': 'Messi', 'squadNumber': 10, 'position': 'Forward'}
    r = client.put('/players/squadnumber/10', json=body)
    app.dependency_overrides.clear()
    assert r.status_code == 204
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from main import app
from databases.player_database import generate_async_session

def test_put_nonexistent_player_returns_404():

    async def mock_session_gen():
        session = AsyncMock()
        session.execute = AsyncMock(return_value=MagicMock(scalars=MagicMock(return_value=MagicMock(first=MagicMock(return_value=None)))))
        session.commit = AsyncMock(return_value=None)
        session.rollback = AsyncMock(return_value=None)
        yield session
    app.dependency_overrides[generate_async_session] = mock_session_gen
    client = TestClient(app)
    body = {'firstName': 'Ghost', 'lastName': 'Player', 'squadNumber': 99999, 'position': 'Midfielder'}
    r = client.put('/players/squadnumber/99999', json=body)
    app.dependency_overrides.clear()
    assert r.status_code == 404
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from main import app
from databases.player_database import generate_async_session

def test_put_squad_number_zero_nonexistent_returns_404():

    async def mock_session_gen():
        session = AsyncMock()
        session.execute = AsyncMock(return_value=MagicMock(scalars=MagicMock(return_value=MagicMock(first=MagicMock(return_value=None)))))
        session.commit = AsyncMock(return_value=None)
        session.rollback = AsyncMock(return_value=None)
        yield session
    app.dependency_overrides[generate_async_session] = mock_session_gen
    client = TestClient(app)
    body = {'firstName': 'Zero', 'lastName': 'Boundary', 'squadNumber': 0, 'position': 'Goalkeeper'}
    r = client.put('/players/squadnumber/0', json=body)
    app.dependency_overrides.clear()
    assert r.status_code == 404
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from main import app
from databases.player_database import generate_async_session

def test_put_body_mismatch_returns_400_not_404():

    async def mock_session_gen():
        session = AsyncMock()
        session.execute = AsyncMock(return_value=MagicMock(scalars=MagicMock(return_value=MagicMock(first=MagicMock(return_value=None)))))
        yield session
    app.dependency_overrides[generate_async_session] = mock_session_gen
    client = TestClient(app)
    body = {'firstName': 'Wrong', 'lastName': 'Number', 'squadNumber': 99, 'position': 'Defender'}
    r = client.put('/players/squadnumber/10', json=body)
    app.dependency_overrides.clear()
    assert r.status_code == 400
    assert r.status_code != 404
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from main import app
from databases.player_database import generate_async_session

def test_put_nonexistent_player_response_body_has_no_2xx():

    async def mock_session_gen():
        session = AsyncMock()
        session.execute = AsyncMock(return_value=MagicMock(scalars=MagicMock(return_value=MagicMock(first=MagicMock(return_value=None)))))
        session.commit = AsyncMock(return_value=None)
        session.rollback = AsyncMock(return_value=None)
        yield session
    app.dependency_overrides[generate_async_session] = mock_session_gen
    client = TestClient(app)
    body = {'firstName': 'Missing', 'lastName': 'Player', 'squadNumber': 1, 'position': 'Forward'}
    r = client.put('/players/squadnumber/1', json=body)
    app.dependency_overrides.clear()
    assert r.status_code == 404
    assert r.status_code != 200
    assert r.status_code != 201
    assert r.status_code != 204
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from main import app
from databases.player_database import generate_async_session

def test_put_large_nonexistent_squad_number_returns_404():

    async def mock_session_gen():
        session = AsyncMock()
        session.execute = AsyncMock(return_value=MagicMock(scalars=MagicMock(return_value=MagicMock(first=MagicMock(return_value=None)))))
        session.commit = AsyncMock(return_value=None)
        session.rollback = AsyncMock(return_value=None)
        yield session
    app.dependency_overrides[generate_async_session] = mock_session_gen
    client = TestClient(app)
    squad = 2147483647
    body = {'firstName': 'Max', 'lastName': 'Int', 'squadNumber': squad, 'position': 'Goalkeeper'}
    r = client.put(f'/players/squadnumber/{squad}', json=body)
    app.dependency_overrides.clear()
    assert r.status_code == 404
