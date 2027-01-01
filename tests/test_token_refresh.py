"""In-memory copy of the token: it must be possible to ignore it when it is stale.

Each gunicorn worker keeps the token payload in `state.tokens` (a five-minute `TTLCache`);
only a logout empties it earlier. A password change writes the new payload into Redis and
into the worker that served the request. The other workers therefore still answered
MUST_CHANGE_PASSWORD to a user who had just chosen their password — measured in production:
3 calls out of 12, for up to five minutes.

`getUserFromToken(..., fresh=True)` is the re-read that was missing.
"""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sources"))

import state
from middleware import getUserFromToken, update_token_payload

TOKEN = "11111111-2222-3333-4444-555555555555"


class FakeRedis:
    def __init__(self, payload=None):
        self.payload = payload
        self.reads = 0

    def get(self, key):
        self.reads += 1
        if self.payload is None:
            return None
        return json.dumps(self.payload).encode()


def payload(must_reset):
    return {"login": "bob@example.com", "id": "bob@example.com",
            "privileges": ["YUL"], "mustResetPassword": must_reset}


class TokenCacheTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, state, "tokens", state.tokens)
        self.addCleanup(setattr, state, "redisserver", getattr(state, "redisserver", None))
        state.tokens = {}

    def test_a_cached_payload_is_served_without_asking_redis(self):
        state.tokens[TOKEN] = payload(True)
        redis = FakeRedis(payload(False))
        state.redisserver = redis
        self.assertTrue(getUserFromToken(None, TOKEN)["mustResetPassword"])
        self.assertEqual(redis.reads, 0, "le cache local doit eviter l'appel a Redis")

    def test_fresh_ignores_the_stale_copy_and_refreshes_it(self):
        # the worker had cached the throttled token; the password has just been changed
        # elsewhere
        state.tokens[TOKEN] = payload(True)
        state.redisserver = FakeRedis(payload(False))
        refreshed = getUserFromToken(None, TOKEN, fresh=True)
        self.assertFalse(refreshed["mustResetPassword"])
        self.assertFalse(state.tokens[TOKEN]["mustResetPassword"],
                         "la copie locale doit etre remplacee par la version fraiche")

    def test_fresh_still_returns_none_when_the_token_is_revoked(self):
        state.tokens[TOKEN] = payload(True)
        state.redisserver = FakeRedis(None)
        self.assertIsNone(getUserFromToken(None, TOKEN, fresh=True))
        self.assertNotIn(TOKEN, state.tokens)

    def test_fresh_populates_the_cache_when_the_worker_had_nothing(self):
        state.redisserver = FakeRedis(payload(False))
        self.assertFalse(getUserFromToken(None, TOKEN, fresh=True)["mustResetPassword"])
        self.assertIn(TOKEN, state.tokens)

    def test_fresh_also_covers_a_redis_outage(self):
        # Redis goes down: we keep the current session rather than send everyone back to
        # the login. The in-memory copy is authoritative until the cache is back.
        class Broken:
            def get(self, key):
                raise ConnectionError("redis is down")

        state.tokens[TOKEN] = payload(True)
        state.redisserver = Broken()
        self.assertTrue(getUserFromToken(None, TOKEN, fresh=True)["mustResetPassword"])


class TokenPayloadUpdateTests(unittest.TestCase):
    """`update_token_payload` : une preference enregistree suit la session ouverte."""

    def setUp(self):
        self.addCleanup(setattr, state, "tokens", state.tokens)
        self.addCleanup(setattr, state, "redisserver", getattr(state, "redisserver", None))
        state.tokens = {}
        self.redis = FakeRedis(payload(False))
        self.redis.ttl_value = 1800
        self.redis.ttl = lambda key: self.redis.ttl_value
        self.redis.set = self._set
        self.redis.writes = []
        state.redisserver = self.redis

    def _set(self, key, value, ex=None):
        self.redis.writes.append((key, ex))
        self.redis.payload = json.loads(value)
        return True

    def test_both_copies_are_updated_and_the_ttl_is_kept(self):
        state.tokens[TOKEN] = payload(False)
        update_token_payload(TOKEN, {"theme": "light"})

        self.assertEqual(state.tokens[TOKEN]["theme"], "light")
        self.assertEqual(self.redis.payload["theme"], "light")
        self.assertEqual(self.redis.writes, [("nyx_tok_" + TOKEN, 1800)])

    def test_a_redis_refusal_still_refreshes_the_worker_copy(self):
        class Broken:
            def get(self, key):
                raise ConnectionError("redis is down")

        state.tokens[TOKEN] = payload(False)
        state.redisserver = Broken()
        update_token_payload(TOKEN, {"theme": "dark"})

        self.assertEqual(state.tokens[TOKEN]["theme"], "dark")

    def test_without_token_or_updates_nothing_is_written(self):
        update_token_payload(None, {"theme": "dark"})
        update_token_payload(TOKEN, {})
        self.assertEqual(self.redis.writes, [])


if __name__ == "__main__":
    unittest.main()
