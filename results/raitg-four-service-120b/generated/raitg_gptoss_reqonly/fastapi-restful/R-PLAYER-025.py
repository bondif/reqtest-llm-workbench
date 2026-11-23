from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_get_players_empty_returns_empty_array():
    response = client.get('/players/')
    assert response.status_code == 200
    assert response.json() == []


from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_post_players_method_not_allowed():
    response = client.post('/players/')
    assert response.status_code == 405


from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_get_players_one_item_boundary():
    # create minimal player (assume only 'name' is required)
    create_resp = client.post('/players/', json={"name": "BoundaryPlayer"})
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert isinstance(created, dict)
    assert isinstance(created.get('id'), int)
    player_id = created['id']
    # fetch list
    get_resp = client.get('/players/')
    assert get_resp.status_code == 200
    data = get_resp.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]['id'] == player_id
    assert data[0]['name'] == "BoundaryPlayer"
    # clean up
    del_resp = client.delete(f'/players/{player_id}')
    assert del_resp.status_code == 200
