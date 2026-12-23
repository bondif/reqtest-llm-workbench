from unittest.mock import AsyncMock, patch
from uuid import UUID
from fastapi.testclient import TestClient
from main import app
from models.player_model import PlayerResponseModel
FAKE_ID = UUID('12345678-1234-5678-1234-567812345678')
FAKE_PLAYER = PlayerResponseModel(id=FAKE_ID, first_name='Lionel', last_name='Messi', squad_number=10, position='Forward')

async def fake_retrieve_by_id(session, player_id):
    if player_id == FAKE_ID:
        return FAKE_PLAYER
    return None

def test_get_player_by_id_position_field_present_and_non_null():
    with patch('services.player_service.retrieve_by_id_async', side_effect=fake_retrieve_by_id):
        client = TestClient(app)
        r = client.get(f'/players/{FAKE_ID}')
        assert r.status_code == 200
        body = r.json()
        assert 'position' in body
        assert body['position'] == 'Forward'
        assert body['position'] is not None
from unittest.mock import patch
from uuid import UUID
from fastapi.testclient import TestClient
from main import app
MISSING_ID = UUID('aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee')

async def fake_retrieve_none(session, player_id):
    return None

def test_get_player_by_nonexistent_id_returns_404_no_position():
    with patch('services.player_service.retrieve_by_id_async', side_effect=fake_retrieve_none):
        client = TestClient(app)
        r = client.get(f'/players/{MISSING_ID}')
        assert r.status_code == 404
        body = r.json()
        assert 'position' not in body
from unittest.mock import patch
from uuid import UUID
from fastapi.testclient import TestClient
from main import app
from models.player_model import PlayerResponseModel
MINIMAL_ID = UUID('00000000-0000-0000-0000-000000000001')
MINIMAL_PLAYER = PlayerResponseModel(id=MINIMAL_ID, first_name='John', last_name='Doe', squad_number=1, position='Goalkeeper', middle_name=None, date_of_birth=None, abbr_position=None, team=None, league=None, starting11=None)

async def fake_retrieve_minimal(session, player_id):
    if player_id == MINIMAL_ID:
        return MINIMAL_PLAYER
    return None

def test_get_player_by_id_position_present_when_all_optional_fields_none():
    with patch('services.player_service.retrieve_by_id_async', side_effect=fake_retrieve_minimal):
        client = TestClient(app)
        r = client.get(f'/players/{MINIMAL_ID}')
        assert r.status_code == 200
        body = r.json()
        assert 'position' in body
        assert body['position'] == 'Goalkeeper'
        assert body['position'] != ''
        assert body.get('middleName') is None
        assert body.get('team') is None
from unittest.mock import patch
from uuid import UUID
from fastapi.testclient import TestClient
from main import app
from models.player_model import PlayerResponseModel
MID_ID = UUID('cafecafe-cafe-cafe-cafe-cafecafecafe')
MID_PLAYER = PlayerResponseModel(id=MID_ID, first_name='Andres', last_name='Iniesta', squad_number=8, position='Midfielder')

async def fake_retrieve_mid(session, player_id):
    if player_id == MID_ID:
        return MID_PLAYER
    return None

def test_get_player_by_id_position_exact_value_not_mutated():
    with patch('services.player_service.retrieve_by_id_async', side_effect=fake_retrieve_mid):
        client = TestClient(app)
        r = client.get(f'/players/{MID_ID}')
        assert r.status_code == 200
        body = r.json()
        assert body['position'] == 'Midfielder'
        assert body['position'] != 'Forward'
        assert body['position'] != 'Goalkeeper'
        assert body['position'] != ''
        assert body['id'] == str(MID_ID)
        assert body['squadNumber'] == 8
from fastapi.testclient import TestClient
from main import app

def test_get_player_by_malformed_uuid_returns_422():
    client = TestClient(app)
    r = client.get('/players/not-a-valid-uuid')
    assert r.status_code == 422
    body = r.json()
    assert 'position' not in body
from unittest.mock import patch
from uuid import UUID
from fastapi.testclient import TestClient
from main import app
from models.player_model import PlayerResponseModel
FULL_ID = UUID('deadbeef-dead-beef-dead-beefdeadbeef')
FULL_PLAYER = PlayerResponseModel(id=FULL_ID, first_name='Sergio', middle_name='Kun', last_name='Ramos', date_of_birth='1986-03-30', squad_number=4, position='Defender', abbr_position='DEF', team='Real Madrid', league='La Liga', starting11=True)

async def fake_retrieve_full(session, player_id):
    if player_id == FULL_ID:
        return FULL_PLAYER
    return None

def test_get_player_by_id_response_schema_contains_position_among_all_fields():
    with patch('services.player_service.retrieve_by_id_async', side_effect=fake_retrieve_full):
        client = TestClient(app)
        r = client.get(f'/players/{FULL_ID}')
        assert r.status_code == 200
        body = r.json()
        assert body['position'] == 'Defender'
        assert body['firstName'] == 'Sergio'
        assert body['lastName'] == 'Ramos'
        assert body['squadNumber'] == 4
        assert body['abbrPosition'] == 'DEF'
        assert body['starting11'] is True
