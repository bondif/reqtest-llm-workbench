from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

# create a player
create_resp = client.post('/players', json={'name':'Alice','team':'A'})
assert create_resp.status_code == 201
player = create_resp.json()
assert isinstance(player, dict)
assert 'id' in player
player_id = player['id']
assert isinstance(player_id, int)

# delete the player
del_resp = client.delete(f'/players/{player_id}')
assert del_resp.status_code == 200
assert del_resp.json() == {'detail':'deleted'}

# verify deletion
get_resp = client.get(f'/players/{player_id}')
assert get_resp.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

nonexistent_id = 999999
del_resp = client.delete(f'/players/{nonexistent_id}')
assert del_resp.status_code == 404
resp_json = del_resp.json()
assert isinstance(resp_json, dict)
assert resp_json.get('detail') == 'Player not found'

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

invalid_id = 0
del_resp = client.delete(f'/players/{invalid_id}')
assert del_resp.status_code == 422
resp_json = del_resp.json()
assert isinstance(resp_json, dict)
assert 'detail' in resp_json
# ensure the validation error mentions the path parameter name
first_err = resp_json['detail'][0] if isinstance(resp_json['detail'], list) else resp_json['detail']
assert 'playerId' in str(first_err)
