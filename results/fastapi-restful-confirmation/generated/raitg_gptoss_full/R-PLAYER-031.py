from fastapi.testclient import TestClient
from main import app
from routes.player_route import simple_memory_cache, CACHE_KEY
client = TestClient(app)
# Create two players
squad1, squad2 = 1001, 1002
resp = client.post("/players/", json={"firstName":"John","middleName":None,"lastName":"Doe","dateOfBirth":"1990-01-01","squadNumber":squad1,"position":"Forward","abbrPosition":"FWD","team":"TeamA","league":"LeagueA","starting11":True})
assert resp.status_code == 201
resp = client.post("/players/", json={"firstName":"Jane","middleName":None,"lastName":"Smith","dateOfBirth":"1992-02-02","squadNumber":squad2,"position":"Midfielder","abbrPosition":"MID","team":"TeamB","league":"LeagueB","starting11":False})
assert resp.status_code == 201
# Clear cache and get players
simple_memory_cache.clear(CACHE_KEY)
r = client.get("/players/")
assert r.status_code == 200
assert r.headers["X-Cache"] == "MISS"
sqs = [p["squadNumber"] for p in r.json()]
assert sqs == [squad1, squad2]
# Second request should hit cache
r2 = client.get("/players/")
assert r2.status_code == 200
assert r2.headers["X-Cache"] == "HIT"
sqs2 = [p["squadNumber"] for p in r2.json()]
assert sqs2 == [squad1, squad2]
# Clean up
client.delete(f"/players/squadnumber/{squad1}")
client.delete(f"/players/squadnumber/{squad2}")

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# Attempt to delete a non-existent player
r = client.delete("/players/squadnumber/9999")
assert r.status_code == 404

from fastapi.testclient import TestClient
from main import app
from routes.player_route import simple_memory_cache, CACHE_KEY
client = TestClient(app)
# Ensure cache is cleared and no players exist
simple_memory_cache.clear(CACHE_KEY)
players = client.get("/players/").json()
for p in players:
    client.delete(f"/players/squadnumber/{p['squadNumber']}")
# Get players after cleanup
r = client.get("/players/")
assert r.status_code == 200
assert r.json() == []
assert r.headers["X-Cache"] == "MISS"
