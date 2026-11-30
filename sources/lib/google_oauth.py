"""Google as an identity provider — the exchange, and nothing else.

The console sends back the `code` Google puts on the redirect, and the route that receives it is
public by nature. What must not be guessed lives here: the URL the browser is sent to, how the code
becomes an identity, and which claim identifies the account.

The rules are the ones `entra_oauth` keeps, minus the directory — a Google account has no tenant:

* **The tokens never leave it.** Google answers an `access_token` and an `id_token`; neither becomes
  the session token (`finalize_login` mints its own) and neither is stored. Only the identity
  crosses, in the profile shape the other providers return.
* **An identity that Google does not vouch for is refused.** `aud` must be this application, the
  issuer must be Google's, the token must be inside its validity window, it must answer the `nonce`
  this browser was given, and the address must be marked **verified** — an unverified address is one
  the person typed, not one Google attested, and matching it would let somebody claim an account
  with an address they do not own.
* **A refusal is an answer, not an exception.** `GoogleError` says Google said no, or said something
  that cannot be trusted; the route turns it into a login failure and an audit line, never a 500.

Any Google account is accepted, as long as a `nyx_user` account already exists for the address: the
provider says who you are, `nyx_user` says what you may open. There is no domain restriction, and
`GOOGLE_UNKNOWN_ACCOUNTS` decides what happens to an identity with no account at all.

Every function that talks HTTP takes the session as an argument, so the tests describe Google's
answers without a network and without mocking `requests`.
"""

import base64
import json
import logging
import time
from urllib.parse import urlencode

logger = logging.getLogger(__name__)

AUTHORIZE = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN = "https://oauth2.googleapis.com/token"

# Google answers both forms depending on the endpoint generation; the identity token carries one of
# them, and both are Google's.
ISSUERS = ("https://accounts.google.com", "accounts.google.com")

# Nothing beyond the identity is read: no `userinfo` call is made, so no scope is asked for that the
# consent screen would have to explain.
SCOPE = "openid email profile"

TIMEOUT = 10
CLOCK_SKEW = 300        # seconds of tolerance on `exp` / `nbf`, for a clock that drifts a little


class GoogleError(Exception):
    """Google refused the exchange, or answered an identity that cannot be trusted."""


def configured(client_id, client_secret, redirect_uri):
    """True when the three settings the sign-in needs are present.

    No identity is checked against a configuration value here — unlike Entra, where the tenant is
    part of the boundary — so there is nothing to validate beyond their presence.
    """
    return bool(client_id and client_secret and redirect_uri)


def authorize_url(client_id, redirect_uri, state, nonce):
    """The URL the browser is redirected to, with a `state` and a `nonce` it must give back."""
    for name, value in (("client id", client_id), ("redirect uri", redirect_uri),
                        ("state", state), ("nonce", nonce)):
        if not value:
            raise ValueError(name + " is required")
    query = urlencode([
        ("client_id", client_id),
        ("response_type", "code"),
        ("redirect_uri", redirect_uri),
        ("scope", SCOPE),
        ("state", state),
        ("nonce", nonce),
        # Google otherwise reuses the browser's session silently: the person is signed in as whoever
        # last opened Gmail on that machine. `select_account` asks.
        ("prompt", "select_account"),
    ])
    return AUTHORIZE + "?" + query


def exchange_code(session, client_id, client_secret, code, redirect_uri=None, nonce=None):
    """The identity behind `code`, or `GoogleError`. The tokens stay inside this call.

    The secret is used here and the browser never sees it: the exchange is server-side, which is why
    the client must be registered as a **Web application** in the Google Cloud console — a "Desktop"
    or "Android" client has no secret to send, and a "Single page application" one would refuse the
    redirect used by the console.
    """
    if not code:
        raise GoogleError("no authorization code")

    payload = {
        "grant_type": "authorization_code",
        "client_id": client_id,
        "client_secret": client_secret,
        "code": code,
    }
    if redirect_uri:
        payload["redirect_uri"] = redirect_uri

    try:
        response = session.post(TOKEN, data=payload, timeout=TIMEOUT)
        body = response.json()
    except Exception as error:
        logger.error("Google token exchange failed", exc_info=True)
        raise GoogleError(str(error))

    if not isinstance(body, dict):
        raise GoogleError("unexpected token answer")
    if body.get("error"):
        # A used code, a wrong secret, a redirect URI that does not match the registration: they
        # all arrive here, and `error_description` is what tells them apart in the log.
        logger.warning("Google refused the code: %s (%s)",
                       body.get("error"), str(body.get("error_description") or "")[:300])
        raise GoogleError(str(body.get("error")))

    id_token = body.get("id_token")
    if not id_token:
        raise GoogleError("no identity token")
    claims = read_claims(id_token, client_id=client_id, nonce=nonce)
    return profile_from_claims(claims)


def read_claims(id_token, client_id=None, nonce=None):
    """The claims of an identity token, checked — never trusted as they arrive.

    The signature is not verified, and does not need to be: the token was fetched by this
    confidential client on a direct TLS call to Google's token endpoint, which is the server
    validation OpenID Connect Core accepts in place of a signature check (§3.1.3.7, item 6). This
    holds **only** for a token received this way — an `id_token` arriving from a browser would need
    its signature checked against Google's keys, which is why nothing here is called on a request
    body.

    What is checked is what a token from elsewhere, or replayed, would get wrong: the audience, the
    issuer, the validity window, the `nonce`, and whether the address is verified.
    """
    segments = str(id_token or "").split(".")
    if len(segments) < 2:
        raise GoogleError("the identity token is not a JWT")
    try:
        claims = json.loads(_decode(segments[1]))
    except Exception:
        raise GoogleError("the identity token cannot be read")
    if not isinstance(claims, dict):
        raise GoogleError("the identity token carries no claims")

    if client_id and str(claims.get("aud") or "") != str(client_id):
        raise GoogleError("the identity token was issued for another application")

    if str(claims.get("iss") or "").rstrip("/") not in [issuer.rstrip("/") for issuer in ISSUERS]:
        raise GoogleError("the identity token does not come from Google")

    now = time.time()
    expiry = _timestamp(claims, "exp")
    if expiry is not None and expiry + CLOCK_SKEW < now:
        raise GoogleError("the identity token has expired")
    not_before = _timestamp(claims, "nbf")
    if not_before is not None and not_before - CLOCK_SKEW > now:
        raise GoogleError("the identity token is not valid yet")

    if nonce and str(claims.get("nonce") or "") != str(nonce):
        raise GoogleError("the identity token answers another sign-in")

    if claims.get("email_verified") is not True:
        # Google fills this for every address it has confirmed. A false (or absent) value is an
        # address the person typed at the consent screen: matching it would let anyone claim an
        # account by naming its address.
        raise GoogleError("the identity carries an address Google does not vouch for")
    return claims


def profile_from_claims(claims):
    """What Google says about the identity, in the shape `github_oauth.fetch_profile` answers.

    The address is the key an account is matched on, and Google is the authority for it: the `email`
    claim when present, otherwise nothing — there is no second field to fall back on, since a Google
    account's `sub` is an opaque number and its `name` is a display string.
    """
    email = str(claims.get("email") or "").strip()
    if "@" not in email:
        raise GoogleError("the identity carries no address")

    firstname = str(claims.get("given_name") or "").strip()
    lastname = str(claims.get("family_name") or "").strip()
    name = str(claims.get("name") or "").strip()
    if not firstname and not lastname and name:
        firstname, lastname = split_name(name)

    return {
        "login": local_part(email),
        "email": email,
        "upn": email,
        "name": name or " ".join(part for part in (firstname, lastname) if part),
        "firstname": firstname,
        "lastname": lastname,
        "oid": str(claims.get("sub") or ""),
        "tid": str(claims.get("hd") or ""),   # the Workspace domain, when the account has one
        "source": "google",
    }


def candidates(profile):
    """The addresses to look for in `nyx_user`, most specific first.

    One address, and only one: the one Google verified. Nothing derived is tried — a local part or a
    display name would match an account on something its holder never proved.
    """
    email = (profile.get("email") or "").strip()
    return [email] if email else []


def local_part(address):
    """`arnaud.marchand` for `arnaud.marchand@gmail.com` — the short name NYX accounts carry."""
    return str(address or "").split("@")[0]


def split_name(name):
    """`("Arnaud", "Marchand")` for one full name, `("Cher", "")` for a single word."""
    words = [word for word in str(name or "").split() if word]
    if not words:
        return "", ""
    if len(words) == 1:
        return words[0], ""
    return words[0], " ".join(words[1:])


def _decode(segment):
    """One base64url segment of a JWT, as text — with the padding the encoding leaves out."""
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(str(segment) + padding).decode("utf-8")


def _timestamp(claims, name):
    """`claims[name]` as a number, or `None` when it is absent or not one."""
    try:
        return float(claims.get(name))
    except (TypeError, ValueError):
        return None
