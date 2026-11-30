"""Signing in with Google: the exchange, the claims, and the account it lands on.

`google_oauth` is tested with a fake session and hand-built identity tokens, because what matters is
how Google's answers are read — a refusal, an ID token issued for another application, one from
another issuer, one that answers another sign-in, one whose address Google has not verified.

Three rules the tests keep an eye on:

* **the tokens are used and dropped** — neither the access token nor the ID token becomes the
  session token, and neither is stored anywhere;
* **an unverified address signs nobody in** — `email_verified` is the only thing that makes an
  address Google's rather than one the person typed at the consent screen;
* **any Google account is accepted**, and `nyx_user` alone decides what it may open.
"""

import base64
import json
import sys
import time
import unittest
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sources"))

try:
    import requests  # noqa: F401

    HAVE_DEPS = True
    DEP_MISSING = ""
except Exception as exc:  # pragma: no cover - depends on the machine running the tests
    HAVE_DEPS = False
    DEP_MISSING = type(exc).__name__ + ": " + str(exc)[:80]

from lib import google_oauth  # noqa: E402

CLIENT_ID = "1234-the-client.apps.googleusercontent.com"


def id_token(claims):
    """An unsigned JWT carrying `claims` — what the token endpoint answers inside its JSON body."""
    def segment(payload):
        raw = json.dumps(payload).encode("utf-8")
        return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")

    return segment({"alg": "none", "typ": "JWT"}) + "." + segment(claims) + ".signature"


def claims_for(**overrides):
    """The claims of a well-formed identity token for this application."""
    claims = {
        "aud": CLIENT_ID,
        "iss": "https://accounts.google.com",
        "exp": int(time.time()) + 3600,
        "nbf": int(time.time()) - 60,
        "sub": "1076",
        "email": "arnaud.marchand@gmail.com",
        "email_verified": True,
        "name": "Arnaud Marchand",
        "given_name": "Arnaud",
        "family_name": "Marchand",
        "nonce": "the-nonce",
    }
    claims.update(overrides)
    return claims


class FakeResponse:
    def __init__(self, status_code=200, payload=None):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload


class FakeSession:
    """Records the calls, answers what the test decided, per URL."""

    def __init__(self, responses=None):
        self.responses = responses or {}
        self.calls = []

    def post(self, url, data=None, headers=None, timeout=None):
        self.calls.append(("post", url, data, headers))
        answer = None
        for known, decided in self.responses.items():
            if url.startswith(known):
                answer = decided
                break
        if isinstance(answer, Exception):
            raise answer
        return answer


@unittest.skipUnless(HAVE_DEPS, "requests absent: " + DEP_MISSING)
class ConfigurationTests(unittest.TestCase):
    def test_the_three_settings_make_the_sign_in(self):
        self.assertTrue(google_oauth.configured("id", "secret", "https://x/oauth"))

    def test_any_missing_setting_leaves_it_unconfigured(self):
        for args in (("", "secret", "https://x/oauth"), ("id", "", "https://x/oauth"),
                     ("id", "secret", "")):
            self.assertFalse(google_oauth.configured(*args))


@unittest.skipUnless(HAVE_DEPS, "requests absent: " + DEP_MISSING)
class AuthorizeUrlTests(unittest.TestCase):
    def url(self, **kwargs):
        values = {"client_id": CLIENT_ID, "redirect_uri": "https://energy.example/oauth",
                  "state": "the-state", "nonce": "the-nonce"}
        values.update(kwargs)
        return google_oauth.authorize_url(**values)

    def test_the_url_goes_to_google_and_carries_what_it_needs(self):
        parsed = urllib.parse.urlparse(self.url())
        query = urllib.parse.parse_qs(parsed.query)
        self.assertEqual(parsed.netloc, "accounts.google.com")
        self.assertEqual(query["client_id"], [CLIENT_ID])
        self.assertEqual(query["response_type"], ["code"])
        self.assertEqual(query["scope"], ["openid email profile"])
        self.assertEqual(query["state"], ["the-state"])
        self.assertEqual(query["nonce"], ["the-nonce"])
        self.assertEqual(query["prompt"], ["select_account"],
                         "sans `select_account`, Google réutilise la session du navigateur")

    def test_the_redirect_uri_is_encoded_as_one_parameter(self):
        url = self.url(redirect_uri="https://energy.example/oauth?next=/apps")
        self.assertIn("redirect_uri=https%3A%2F%2Fenergy.example%2Foauth%3Fnext%3D%2Fapps", url)

    def test_a_missing_piece_is_an_error_not_a_half_url(self):
        for name in ("client_id", "redirect_uri", "state", "nonce"):
            with self.assertRaises(ValueError):
                self.url(**{name: ""})


@unittest.skipUnless(HAVE_DEPS, "requests absent: " + DEP_MISSING)
class ExchangeTests(unittest.TestCase):
    def exchange(self, body, code="the-code", nonce="the-nonce"):
        session = FakeSession({google_oauth.TOKEN: FakeResponse(payload=body)})
        return google_oauth.exchange_code(session, CLIENT_ID, "the-secret", code,
                                          "https://energy.example/oauth", nonce=nonce), session

    def test_a_code_becomes_the_identity_it_was_issued_for(self):
        profile, session = self.exchange({"id_token": id_token(claims_for())})
        self.assertEqual(profile["email"], "arnaud.marchand@gmail.com")
        self.assertEqual(profile["login"], "arnaud.marchand")
        self.assertEqual(profile["firstname"], "Arnaud")
        self.assertEqual(profile["source"], "google")
        self.assertEqual(len(session.calls), 1)
        self.assertEqual(session.calls[0][1], google_oauth.TOKEN)

    def test_the_exchange_sends_the_secret_and_the_redirect_the_registration_knows(self):
        _, session = self.exchange({"id_token": id_token(claims_for())})
        payload = session.calls[0][2]
        self.assertEqual(payload["client_secret"], "the-secret")
        self.assertEqual(payload["redirect_uri"], "https://energy.example/oauth")
        self.assertEqual(payload["grant_type"], "authorization_code")

    def test_a_refusal_becomes_an_error_not_a_profile(self):
        with self.assertRaises(google_oauth.GoogleError):
            self.exchange({"error": "invalid_grant", "error_description": "code already used"})

    def test_an_answer_without_identity_token_is_refused(self):
        with self.assertRaises(google_oauth.GoogleError):
            self.exchange({"access_token": "ya29.xxx"})

    def test_an_unreadable_answer_is_refused(self):
        with self.assertRaises(google_oauth.GoogleError):
            self.exchange(ValueError("not json"))

    def test_an_empty_code_never_reaches_the_network(self):
        session = FakeSession({google_oauth.TOKEN: FakeResponse(payload={"id_token": "x"})})
        with self.assertRaises(google_oauth.GoogleError):
            google_oauth.exchange_code(session, CLIENT_ID, "the-secret", "")
        self.assertEqual(session.calls, [])


@unittest.skipUnless(HAVE_DEPS, "requests absent: " + DEP_MISSING)
class ClaimsTests(unittest.TestCase):
    def read(self, **overrides):
        return google_oauth.read_claims(id_token(claims_for(**overrides)),
                                        client_id=CLIENT_ID, nonce="the-nonce")

    def test_a_token_issued_for_this_application_is_accepted(self):
        self.assertEqual(self.read()["email"], "arnaud.marchand@gmail.com")

    def test_both_issuer_forms_google_uses_are_accepted(self):
        for issuer in ("https://accounts.google.com", "accounts.google.com"):
            self.assertEqual(self.read(iss=issuer)["aud"], CLIENT_ID)

    def test_a_token_for_another_application_is_refused(self):
        with self.assertRaises(google_oauth.GoogleError):
            self.read(aud="another-client")

    def test_a_token_from_another_issuer_is_refused(self):
        with self.assertRaises(google_oauth.GoogleError):
            self.read(iss="https://login.microsoftonline.com/whatever/v2.0")

    def test_an_expired_token_is_refused(self):
        with self.assertRaises(google_oauth.GoogleError):
            self.read(exp=int(time.time()) - 3600)

    def test_a_token_not_valid_yet_is_refused(self):
        with self.assertRaises(google_oauth.GoogleError):
            self.read(nbf=int(time.time()) + 3600)

    def test_a_token_answering_another_sign_in_is_refused(self):
        with self.assertRaises(google_oauth.GoogleError):
            self.read(nonce="another-nonce")

    def test_an_unverified_address_is_refused(self):
        # The case that matters: a Google account may carry an address the person typed at the
        # consent screen. Matching it would hand them the NYX account of that address.
        for value in (False, None, "false"):
            with self.assertRaises(google_oauth.GoogleError):
                self.read(email_verified=value)

    def test_something_that_is_not_a_jwt_is_refused(self):
        with self.assertRaises(google_oauth.GoogleError):
            google_oauth.read_claims("not-a-token", client_id=CLIENT_ID)
        with self.assertRaises(google_oauth.GoogleError):
            google_oauth.read_claims("", client_id=CLIENT_ID)


@unittest.skipUnless(HAVE_DEPS, "requests absent: " + DEP_MISSING)
class ProfileTests(unittest.TestCase):
    def test_the_profile_carries_the_name_and_the_workspace_domain(self):
        profile = google_oauth.profile_from_claims(claims_for(hd="snuids.ovh"))
        self.assertEqual(profile["name"], "Arnaud Marchand")
        self.assertEqual(profile["tid"], "snuids.ovh")
        self.assertEqual(profile["oid"], "1076")

    def test_a_full_name_is_split_when_google_sends_no_parts(self):
        profile = google_oauth.profile_from_claims(
            claims_for(name="Arnaud Marchand", given_name="", family_name=""))
        self.assertEqual((profile["firstname"], profile["lastname"]), ("Arnaud", "Marchand"))

    def test_an_identity_without_an_address_is_refused(self):
        with self.assertRaises(google_oauth.GoogleError):
            google_oauth.profile_from_claims(claims_for(email=""))

    def test_the_account_candidates_are_the_verified_address_only(self):
        profile = google_oauth.profile_from_claims(claims_for())
        self.assertEqual(google_oauth.candidates(profile), ["arnaud.marchand@gmail.com"])
        self.assertEqual(google_oauth.candidates({}), [])
