"""
v2.11.0 AMA 31/OCT/2019  Fixed a security issue that occured when the login is the mail address and get tokenized.
v2.12.0 VME 07/JAN/2020  Send a message to delete a token from all instances of the rest api when Logout.
v2.13.0 VME 23/JAN/2020  TTL tokens dictionnary, to avoid an alive token in the rest api and dead in redis.
v2.14.0 VME 05/FEB/2020  File system v1
v2.14.3 AMA 05/FEB/2020  Scrolls IDs are now correctly deleted
v2.15.0 VME 20/FEB/2020  Login will send all privileges and filters if admin
v2.15.1 VME 20/FEB/2020  Bug fixing
v3.0.0  AMA 23/FEB/2020  Compatible with elastic version 7.4.2
v3.0.1  VME 05/MAR/2020  Redisign of the files end point
v3.0.2  VME 15/MAR/2020  Fixed a few postgresql issues
v3.1.0  VME 15/MAR/2020  Fixed an issue when % character is used in kibana
v3.3.1  AMA 06/Apr/2020  Fixed a privilege issue for collections with filtered columns
v3.3.2  AMA 09/Apr/2020  Token added to upload route
v3.3.3  AMA 10/Apr/2020  Added headers to send message API
v3.4.0  AMA 15/Apr/2020  Query filter can use elastic seacrh queries
v3.5.0  VME 15/Apr/2020  passing header "upload_headers" to broker when calling upload endpoint
v3.6.0  AMA 17/Apr/2020  PG queries can use an offset
v3.6.3  AMA 18/Apr/2020  PG queries support ordering
v3.7.2  AMA 22/Apr/2020  Pagination supported in Elastic Search
v3.8.0  AMA 07/May/2020  Dynamic query filters
v3.9.0  AMA 07/May/2020  Lambda rest api added
v3.9.1  AMA 07/May/2020  App tag added
v3.10.0 VME 19/May/2020  Elastic version send back to ui (/config)
v3.10.1 VME 24/Jun/2020  Add querySize parameter for query selecter
v3.10.2 AMA 15/Jul/2020  Filters and privileges retrieved for user with the "user" privilege
v3.11.0 AMA 12/Nov/2020  Cookie flags added: secure=True,httponly=True
v3.12.0 VME 26/Jul/2021  Google Login
v3.13.0 VME 27/Jul/2021  Fix bug on status and error (requiring A1 and A2 privileges...)
v3.14.0 VME 19/Nov/2021  Get endpoint for onfleet webhook creation
v3.14.1 VME 24/Nov/2021  Modification of the onfleet webhook
v3.14.2 VME 02/Oct/2023  WOOP - Creation of the woop deliveries endpoint
v3.14.3 VME 18/Oct/2023  WOOP - Fix api bug (date format)
v3.14.4 VME 21/Nov/2023  WOOP - Add metadata on Onfleet task
v3.14.5 VME 21/Nov/2023  WOOP - Add order number in task notes
v3.15.0 AMA 14/Jun/2025  Added SQL Server support
v3.16.0 JIG 23/Sep/2025  Added AD support
v3.17.0 AMA 26/Sep/2025  Create Kibana short url
v3.18.0 AMA 26/Sep/2025  Added elastic 8 support
v3.18.7 AMA 18/Apr/2026  Re added datasource via API
v3.18.8 AMA 18/Apr/2026  AMQC privilege added to login and logout
v3.18.9 AMA 16/May/2026  Datasource endpoint supports flat parameter to return records directly
v3.19.0 AMA 31/May/2026  Pydantic for configuration and environment variables
v3.20.0 AMA 31/May/2026  Split into multiple modules
v3.21.0 AMA 31/May/2026  Fix datasource endpoint when using ELK SQL and ELK SSL
v3.21.1 AMA 24/Jun/2026  Fix a translation issue in menus
v3.21.2 AMA 01/Oct/2026  Security: restrict /streamfile to allowed roots
v3.21.3 AMA 01/Oct/2026  Security: remove tokens and credentials from logs
v3.21.4 AMA 01/Oct/2026  Fix SQL Server CRUD (POST/DELETE used the Postgres connection)
v3.21.5 AMA 01/Oct/2026  Require a token for /files uploads
v3.21.6 AMA 01/Oct/2026  Restore /streamfile access to /logs by default
v3.21.7 01/Oct/2026  Reject missing two-factor codes, consume valid codes, and stop logging them
v3.21.8 01/Oct/2026  Parameterize PostgreSQL and SQL Server generic CRUD queries
v3.21.9 01/Oct/2026  Restrict file operations to authorized app roots and log access
v3.21.10 01/Oct/2026  Restore legacy /logs paths in listdir and file downloads
v3.21.11 02/Oct/2026  Security: upgrade Flask/Werkzeug/requests/urllib3/cryptography dependencies
v3.21.12 02/Oct/2026  Update gunicorn, redis, cachetools, stomp.py and socketio dependencies
v3.21.13 02/Oct/2026  Security: update urllib3/cryptography/pyasn1/requests and stop storing raw tokens in history
v3.21.18 25/Oct/2026  Retire the legacy Dockerfile/requirements path, add requirements7 CI, and report the correct version
v3.22.0 01/Nov/2026  Configuration bundle: export the platform design and plan/apply its import
v3.22.1 01/Nov/2026  Authorization: Bearer *** on every route; /healthz and /metrics added
v3.22.2 01/Nov/2026  Log rollover is serialised between gunicorn workers (no more lost archives)
v3.22.3 01/Nov/2026  Metrics carry the worker pid, so rate() stops reading the counter as resetting
v3.22.18 03/Nov/2026  A save that cannot read the account is refused instead of resetting its password
v3.22.17 02/Nov/2026  Editing an account no longer resets its password
v3.22.16 02/Nov/2026  Facets: covered, and no longer built on an index the account cannot read
v3.22.15 02/Nov/2026  Coverage badge fed by CI, and master now runs the suite
v3.22.14 02/Nov/2026  File routes downloaded, zipped and uploaded under test; floor at 45
v3.22.13 02/Nov/2026  Repository language: English log messages, API messages and test assertions
v3.22.12 02/Nov/2026  Coverage enters CI: 43 % measured, a floor of 40, and a skip now fails the job
v3.22.11 02/Nov/2026  pyasn1 0.6.5 (four high Dependabot alerts on the ASN.1 parser)
v3.22.10 02/Nov/2026  Counters are summed across workers, and the gunicorn logs finally rotate
v3.22.9 01/Nov/2026  New accounts get a random password and cannot use the API until they change it
v3.22.8 01/Nov/2026  /config exposes the data-controller mentions, so the privacy notice is edited without a rebuild
v3.22.7 01/Nov/2026  Auth failures go to a dated index, so the curator can expire them after 7 days
v3.22.6 01/Nov/2026  A missing document is no longer an API error, and users are found by login when their _id differs
v3.22.5 01/Nov/2026  Auth failures are actually traced (the ES client is opensearchpy, which wants body=)
v3.22.4 01/Nov/2026  Login is protected against brute force (Redis counters per account and per IP,
                     ladder 30 s / 5 min / 1 h, 429 with Retry-After, failures traced in nyx_authfail)
v3.22.23 08/Nov/2026 Security: the public surface is closed by default — no CORS reflection, no
                     auto-loaded extension (WOOP answered unauthenticated calls), the Onfleet
                     webhook echoes as text/plain and needs a shared secret, ?apikey= no longer
                     accepts a session token, and the token refusals answer 401/403
v3.22.24 08/Nov/2026 A dashboard export under 3 000 hits works again: pandas removed
                     ExcelWriter.save() in 2.0 and the image runs 2.2.3, so kibana_load answered
                     500; output=csv writes a CSV instead of an Excel file, the index is no longer
                     exported as a column, and a failed export says why
v3.22.26 08/Nov/2026 GitHub sign-in: an existing account signs in from its GitHub identity
                     (GET /cred/oauth/state returns the URL and binds a one-time state to the
                     browser, POST /cred/login_github finishes the session); the stub that answered
                     a hard-coded identity and logged the provider's answers is gone
v3.22.25 08/Nov/2026 Security: the SQL of a pg_search is no longer built with the request body —
                     the ${FILTER} term is bound, the sort column must be declared by the
                     application, and size/page are integers inside bounds. The worker image is
                     built from the API image of the same release, so the two cannot drift
v3.22.27 09/Nov/2026 A UI preference lands on the caller's document, whatever login the form took:
                     `id` holds the typed login (`amarchand`) while eight accounts are indexed
                     under their address, so the write answered 404 document_missing_exception —
                     `storage_failed` in the console. The payload now carries `docid`, and a token
                     issued before it is resolved by login; the password change uses it too
v3.22.28 09/Nov/2026 Elasticsearch 6 is no longer supported: the 26 `if elkversion >= 7` guards,
                     28 `doc_type=` arguments and the 14 try/except retries they needed are gone,
                     along with the two `hits.total` shapes and the two `_type` fields. The
                     installed client is opensearch-py 2.x, whose calls have no `doc_type`
                     parameter at all — the ES6 branches could only raise. The API now refuses to
                     start on a cluster below 7 instead of answering 400s on every read.
v3.22.29 09/Nov/2026 A facet request on an index created without a mapping answers instead of
                     returning 500: `get_mappings` read `mappings.properties` unguarded, and a
                     `KeyError` came out of `queryFilter`. An unknown mapping now means "no
                     `.keyword` sub-field", which is what the facet code already handles.
v3.22.30 11/Nov/2026 The WOOP/Onfleet extension is removed. It had not been loaded since the
                     extension loader became an explicit setting (`EXT_MODULES`, empty on this
                     instance), and the client integration it existed for is gone. The loader and
                     `sources/extensions/` stay for the next extension.

v3.22.31 11/Nov/2026 The console submits a report through the API instead of forging the job

v3.22.32 11/Nov/2026 An inactive account no longer receives a token

v3.22.33 13/Nov/2026 GitHub identities that have no account can be filed, disabled

v3.22.34 13/Nov/2026 The account filed for a GitHub identity carries its name

v3.22.35 13/Nov/2026 A disabled account loses its session at the next request

v3.22.36 13/Nov/2026 A cut session says why, to every call in flight
  Dropping the token of a disabled account was not enough: the console makes several calls at once
  and the ones landing after the drop read `UNKNOWN_TOKEN` — the "lost session, try again" story —
  while the first one said `ACCOUNT_INACTIVE`. The reason is now left in Redis for five minutes
  (`nyx_tokcut_<token>`), so every call hears the same answer and the console lands on the page that
  explains the account was disabled. After that the token is simply unknown.

  `inactive` was read once, when the token was minted: an account disabled by an administrator kept
  its session for the day Redis holds the token. `token_required` now asks `lib/account_state.py`
  whether the account behind the token is still allowed in; if not it drops the token and answers
  `ACCOUNT_INACTIVE` (401). The document is read through a one-minute Redis cache, so the API does
  not take an Elasticsearch round trip per call, and the routes that write a `nyx_user` document
  drop that cache, so an administrator's decision takes effect on the next request. Any failure —
  Redis down, document unreadable — is read as active: the check closes a door, it does not guard it.

  `github_oauth.fetch_profile` keeps what the profile says — `login`, `name` split on the last space,
  and the verified address — where `fetch_identity` only carried the pair. The filed account gets its
  `firstname`/`lastname` (falling back on the login when the profile has no name) and the verified
  `email`; an address typed into GitHub but never confirmed is logged and not stored, and no phone is
  ever available because GitHub has none.

  `GITHUB_UNKNOWN_ACCOUNTS=inactive` turns an unknown GitHub identity into a `nyx_user` document
  that is disabled and carries no privileges, instead of `Bad Credentials`. The sign-in is still
  refused — `finalize_login` answers `ACCOUNT_INACTIVE` and the console shows the page explaining
  it — so filing an account grants nothing: an administrator clears `inactive` and grants the
  privileges. The default stays `refuse`, and any other value is read as `refuse`, so a typo closes
  the door rather than opening it.

  `nyx_user.inactive` (opt-in: a document without the field is active) is checked in
  `finalize_login`, the single place every sign-in path goes through — password, GitHub, Google. The
  answer is `{"error": "ACCOUNT_INACTIVE"}`, which the console turns into the page explaining what to
  do. The check runs after the password is verified, so it never tells an anonymous caller whether an
  address exists, and it does not count as a wrong password in the brute-force counters.

  `/report/generate` and `/report/regenerate` build the job from the stored definition, the
  authenticated session and an identifier of their own; the caller sends an id and parameter values.
  `/sendmessage` stays closed to non-administrators, and a `reporteditor` account can finally generate
  a report instead of receiving `403 destination not allowed` with nothing on screen.

v3.22.37 14/Nov/2026 A Microsoft Entra ID identity signs in the way a GitHub one does
  `GET /cred/oauth/state` now answers `?provider=entra` (GitHub stays the default, and answers what
  it answered before), and `POST /cred/login_sso` finishes whichever sign-in the state was issued
  for — the provider travels in the Redis record, so the console has one return page and cannot
  choose the provider itself. `POST /cred/login_entra` names it for callers that prefer to, and
  `POST /cred/login_github` keeps working unchanged.

  `lib/entra_oauth.py` holds the exchange and nothing else. The identity token is read from the
  token endpoint's own answer and checked before anything is believed: `aud` is our client id, `tid`
  is `ENTRA_TENANT_ID`, `iss` repeats that directory, `exp`/`nbf` are current, and `nonce` is the one
  this browser was given. `ENTRA_TENANT_ID` is the **directory id**, a GUID — a domain name is read
  as "not configured", so the console shows no button instead of a sign-in that would fail after the
  fact. The signature is not verified because it does not need to be: the token arrives on the TLS
  connection this confidential client opened to the tenant's token endpoint, which is the server
  validation OIDC Core accepts in place of a signature check for that case (§3.1.3.7) — nothing is
  ever read from an `id_token` a browser sends. Neither the access token nor the ID token is stored:
  the session token is minted by `finalize_login`, as for every other sign-in, which is also where
  `ACCOUNT_INACTIVE` still comes from — a fourth provider added no second copy of that rule.

  An Entra identity is matched on the address the directory vouches for: the `email` claim, or
  `preferred_username` (the sign-in name) when the directory sets none. No short name is derived and
  tried — that would land an identity on an account whose address it does not hold. `inactive` is
  accepted there too (`ENTRA_UNKNOWN_ACCOUNTS`), and the account it files is disabled, carries no
  privileges, `source: "entra"`, the address as its document id and the sign-in name's local part as
  its `login`; `/config` gains `login.entra`, which the same test as the route decides. Four
  settings, and the redirect URI is registered as a **Web** platform: the code is exchanged
  server-side with the client secret, which a "Single page application" registration does not have.

  `tests/test_entra_oauth.py` (55 cases: the module against a fake session and hand-built tokens, the
  routes through the real application) pins the refusals — another directory, another application,
  an expired token, a replayed nonce, a state posted to the other provider's callback — and the two
  sign-ins that must keep working, GitHub's included. **626 tests**.

v3.22.38 14/Nov/2026 An account without a password is refused, not a 500
  An account filed by a sign-in through GitHub or Entra ID (`*_UNKNOWN_ACCOUNTS=inactive`) carries
  **no** `password` field: it can only come in through that provider. `/cred/login` indexed the field
  directly, so trying a password on such an account raised `KeyError` and the only unauthenticated
  route of the platform answered **500 Internal Server Error** — reported as "what is the password of
  the stub user?", which is the right question: there is none. The hash is now read defensively
  (`or ""`), a missing one is simply not verified, and the route falls through to the same refusal
  every other wrong credential gets. `/cred/changepassword` had the same read and answered a 500 to a
  session that tried to change a password it does not have; it now answers `wrongpassword`.

  Two cases in `tests/test_routes_auth.py`: a login on a password-less account answers 200 with
  `Bad Credentials` and counts one failure, and a change of password on such an account answers
  `wrongpassword` without writing anything. **628 tests**, coverage 82 %.

v3.22.39 16/Nov/2026 Two operators no longer overwrite each other in silence
  `POST /generic/<index>/<object>` indexed whatever the last browser had loaded: two people
  editing the same record meant the second save erased the first one's work, with no error and no
  trace. The write route now honours a precondition — `If-Match: "<seq_no>-<primary_term>"`, or
  `?seq_no=`/`?primary_term=` for a client that cannot set a header — and forwards it to the cluster
  as `if_seq_no`/`if_primary_term`: a stale version writes nothing and answers **409** with the
  document that won, so the console can show both versions and let the operator decide. `*` means the
  record must exist (a save must not resurrect a row someone deleted meanwhile) and answers 412
  otherwise; an unreadable header is a 400, because a check silently turned into "no check" is the
  defect this closes. `GET` serves the version (`ETag`, plus `seq_no`/`primary_term` in the body) and
  `generic_search` now asks the cluster for `seq_no_primary_term`, so every row of a list carries the
  numbers its editor sends back.
  The header stays **optional**: the workers, the mobile clients and the integrations post unasserted
  and keep the old last-write-wins behaviour, which is also what the console's other editors still
  do. The PostgreSQL applications are not covered — their tables have no version column to compare.
  `tests/test_concurrency.py` holds the parsing on its own (16 cases: the weak validator, the bare
  sequence, the query fallback, everything that must be refused instead of ignored) and
  `tests/test_routes_data.py` the wiring (15 cases: a stale write, the second of two dialogs, a
  stale delete, the version a write returns, the hash stripped from a conflict body). The write
  returns the version it produced, so a screen
  that saves twice — an inline cell edit — does not get a 409 from the bump of its own first write.
  **659 tests**, coverage 82 %.

v3.22.40 22/Nov/2026 A download is named after what it contains
  Every table export was written as `export_<uuid4>.<ext>`: no table, no date, nothing to tell two
  exports of the same screen apart once on disk. One user's file began with `export_bad…`, which is
  what the first three hex digits of a random uuid look like — a one-in-4096 coincidence, and the
  whole of what the name said.
  `lib/exportnames.py` builds it instead: the index (`sites-2026.11`), the SQL application's title
  (`EnergyVolsem`, its id when it has none) or the fixed `dashboard` for a Grafana export, then the
  minute and six random hex digits (`sites-2026.11_20261122-1326_a1b2c3.xlsx`). Three reasons the
  name cannot be free text: it is also the URL the console opens (`window.open`, `#` would truncate
  it as a fragment, `?` opens a query, `%` breaks decoding), it is the file name a static nginx
  serves — there is no `Content-Disposition` to override the display — and it is written on someone
  else's machine, where the rules are the client's. So: `[A-Za-z0-9._-]` only (accents folded,
  everything else `_`), the stem cut at 80 characters — `NAME_MAX` is 255 bytes and the longest
  index of this cluster is 66 — the Windows-reserved stems prefixed, a short random suffix that
  makes truncation and two exports in the same minute harmless, and the extension taken from a
  whitelist (`csv`, `xlsx`) instead of the request.
  `tests/test_exportnames.py` holds the maker on its own (12 cases); the three call sites are pinned
  in `tests/test_shared_helpers.py` and `tests/test_pg_data.py`. **673 tests**, coverage 82 %.

v3.22.41 22/Nov/2026 The export worker no longer logs the password hash
  `account_behind()` returns the `nyx_user` record of the account behind an export request, and
  `remoteLoadData()` logs the message it receives — record included. Every delegated export (above
  5000 rows, 3000 for a dashboard) therefore wrote the account's `pbkdf2` hash and its phone number
  into `docker logs` and into the rotated log files on disk. Neither is used: the rights come from
  `may_export`, the mail is addressed to `user['id']`, the greeting to firstname/lastname. Both
  fields are dropped where the record is read, so nothing downstream can log them again.
  **674 tests**, coverage 82 %.

v3.22.42 29/Nov/2026 The Elasticsearch client is elasticsearch-py 8, not the OpenSearch one
  `nyx_rest` talked to Elasticsearch through `opensearch-py`, the *OpenSearch* client, and only
  worked against an Elasticsearch server by tolerance: no `doc_type`, `body=` everywhere, and a
  client that would not follow the next major. The dependency becomes `elasticsearch==8.19.3`,
  the client of the server this stack pins. Three imports and two constructions change:
  `basic_auth` replaces `http_auth`, `use_ssl` disappears (the scheme is in the host) and the
  `requests` connection class is gone from 8.x. Two `bulk(body)` calls become `bulk(body=...)`:
  the first positional argument of `bulk()` is now `operations`, so the old spelling would have
  sent the ndjson as a list of operations. The calls themselves are unchanged otherwise.
  Verified at parity with the previous client (665 tests on both sides of the change), and in
  read-only against the production cluster 8.19.23: `info`, `health`, `_cat/indices`, a `search`
  with `body=`, `get_mapping` and a `get` with `ignore=[404]`. `body=` and `ignore=` now emit
  DeprecationWarnings — the next cleanup, not a breakage. **674 tests**, coverage 82 %.

v3.22.43 29/Nov/2026 The client gets a host it accepts, so the API boots again
  v3.22.42 was deployed and **took the API down**: `ELK_URL` in production is the bare service
  name `elasticsearch`, the branch built `http://elasticsearch`, and `elasticsearch-py` 8 raises
  `ValueError: URL must include a 'scheme', 'host', and 'port' component` where the previous
  client defaulted the port to 9200. Every worker failed at import; gunicorn only said
  `Worker failed to boot.` and the traceback sat in the log file, so the container was rolled
  back to v3.22.41 within minutes. `Settings.elk_host()` now builds the host in one place —
  scheme from `ELK_SSL`, port from `ELK_PORT` when the value does not carry one, a value that
  brings its own scheme used as it is — and both processes build their client from it. The
  duplication that made the two disagree (`nyx_rest_helper` skipped the port when the URL had a
  scheme) is gone, and six tests pin the production value verbatim. Covered by
  `tests/test_helper_settings.py::ElkHostTest`.

v3.22.44 29/Nov/2026 No call site hands the client a raw `body` any more
  `elasticsearch-py` 8 deprecates `body=` and the 9.x client removes it, so the 23 call sites
  that still passed one would have failed at the next major. They now pass the body's keys as
  named arguments; the translation lives in `es_params.search_kwargs()`, which renames the five
  keys the client renamed (`aggs`, `_source`, `_source_includes`, `_source_excludes`, `from`) and
  forwards the rest unchanged. `bulk(body=…)` became `bulk(operations=…)`, `update(body={"doc":
  …})` became `doc=…`, `clear_scroll(body={"scroll_id": …})` became `scroll_id=…`, and
  `index(body=…)` became `document=…` — which also stops `data.py` from sending a document as
  the JSON *text* it arrived in: a string was accepted as a raw body, and would have been
  indexed as one string. The `try/except TypeError` that guessed between the old clients'
  spellings in `auth.py` is gone.
  Verified against the production cluster before deploying: nine queries (the login lookup with
  its boost, an `ids` lookup, the translations, the app list with a sort, a `terms` aggregation,
  the Kibana dashboards, `from`/`size`, `_source`, and an empty body) run in both spellings
  returned **identical** totals, document ids and bucket counts. `tests/test_es_params.py` pins
  the translation and fails the build if `body=` or `ignore=` comes back at any call site.
  **685 tests**.

v3.22.45 29/Nov/2026 Three positional calls the client refuses, and a query that had no `bool`
  v3.22.44 deployed cleanly but broke three pages in production: Activity, Lambda, and every
  application backed by Postgres. `elasticsearch-py` 8 rejects positional arguments where the
  OpenSearch client accepted them, and three call sites were still written that way —
  `es.indices.get_mapping(index)`, `es.get("nyx_app", id=…)` and `es.msearch(ndjson)` — all three
  raising `TypeError: Positional arguments can't be used with Elasticsearch API methods` inside
  a route, which Flask turns into a bare 500. The msearch now hands the client the list of
  searches it expects. `tests/test_es_params.py::NoPositionalArgumentsTest` walks the AST and
  fails the build if a positional call comes back.
  The same pages also failed whenever a screen sent a query with no `bool/must` (a plain
  `{"match_all": {}}`), because `can_use_indice` read `query["bool"]["must"]` and raised
  `KeyError: 'bool'`. The query is now wrapped — as the only clause of a `bool/must` — instead of
  being replaced, so the restriction it applies still covers the question the caller asked.
  **686 tests**.

v3.22.46 29/Nov/2026 The client's responses serialise, so a module's details show again
  Clicking a module in the console opened `/generic/nyx_module_info-2026.11/<id>` and got a 500:
  `elasticsearch-py` 8 answers with `ObjectApiResponse`, a Mapping that reads like the dict the
  OpenSearch client returned but that `json.dumps` refuses — and Flask serialises the route's
  answer with `json.dumps`. Every route returning a document (module details, an alert, an app)
  therefore failed after the query had already succeeded, with a 500 that carried no trace of
  the query. The applications's JSON provider now unwraps the response through
  `es_params.unwrap_response()`, and leaves every other type to Flask's own handler — datetimes
  and decimals included. Covered by `tests/test_es_params.py::UnwrapResponseTest`, which also
  fails if the provider stops being installed. **689 tests**.

v3.22.47 29/Nov/2026 A response is not a dict, so generating a report said "unknown report"
  Generating a report answered 404 `{"error": "unknown report"}` for definitions that exist:
  `reports.load_definition()` guards its read with `isinstance(hit, dict)`, and the client's
  `ObjectApiResponse` inherits from `ApiResponse` — **not from `dict`, and not from
  `collections.abc.Mapping` either** — so the guard was false and the definition was discarded
  after a successful read. The same guard in `data.py` meant a write never returned its
  `_seq_no`, so a screen that saves twice asserted a stale version and got a 409 on its own
  second save. Both now unwrap the response through `es_params.as_dict()`.
  `tests/test_es_params.py::AsDictTest` covers the unwrapping and fails first if the transport
  ever starts returning real dictionaries. **692 tests**.

v3.22.48 29/Nov/2026 Mass delete: the selection goes to the engine in one request
  The console only deleted one record at a time. Two routes now take a selection:
  `POST /mass_delete/<index>` builds a single `_bulk` of deletes, and
  `POST /pg_mass_delete/<index>/<col>` runs one statement per key on one connection, in one
  transaction. Each Elasticsearch line carries its own `_index`, so a wildcard screen
  (`nyx_apicalls-*`) works: the documents live in dated indices, and a line without an index
  would be applied to the pattern, which the cluster refuses.
  The guards are those of the single delete: token, right on the index, administrator on the
  indices that carry the privileges (`nyx_user` and friends), and `nyx_user` cache invalidation.
  A missing document counts as deleted (it is gone, which is what was asked); anything else is
  reported per line so the interface can name what stayed. **701 tests**.

v3.22.49 29/Nov/2026 v3.22.48 shipped the mass-delete routes without registering them
  The module `routes/mass_delete.py`, its tests and its changelog entry were there, and the
  application never imported it nor called its `register()`: both endpoints answered 404 in
  production while everything looked finished. That is the failure mode of every route module —
  a file that exists, a suite that passes, and nothing mounted.
  `tests/test_es_params.py::RouteRegistrationTest` walks `routes/*.py` and fails the build when a
  module is neither imported nor registered. **702 tests**.

v3.22.50 29/Nov/2026 a finished export announces itself to the browser
  A large export is still written by `nyx_rest_helper` into the folder nginx serves, and the mail
  still goes out, but the worker now also publishes on `/topic/TO_UI` — the channel the report
  runner already uses — with `notif_code: "export_ready"` and the URL it just wrote. The console
  shows it as a notification with a link, so the caller no longer has to open the mailbox to find
  a file that existed seconds after the request.
  The link is the one the worker produced, never a value from the message; a broker that cannot
  publish is logged and does not cost the caller its file. **709 tests**.

v3.22.51 29/Nov/2026 the notification goes out before the mail, which is broken in production
  The first deployment of v3.22.50 announced nothing. `sendMail` re-raises, and every export in
  production dies on `SMTPAuthenticationError: (535, '5.7.1 Authentication failed')` for the
  reporting mailbox: the file is written, the mail fails, the handler stops — and the notification
  placed after it was never reached. The mail has been failing for every large export all along,
  which is what the notification was meant to stop depending on.
  `notify_export_ready` now runs first, so a refused SMTP login no longer costs the announcement.
  A test makes `sendMail` raise and asserts the message is still published. **710 tests**.

v3.22.52 30/Nov/2026 a failing SQL datasource says so instead of answering "no data"
  A SQL datasource runs through `/_sql`. When the engine refuses the query — the case that broke
  the Vega panels: `@timestamp` mapped `long` in one index of the `nyx_apicalls*` family and `date`
  in the others, so the whole pattern was unreadable — the response carries neither `columns` nor
  `hits`. The route fell through both branches, built an empty frame and answered
  `{"error": "", "records": []}`: a panel that had worked the day before simply showed nothing,
  and no log line said why.
  The engine's reason is now logged at ERROR with the datasource name and returned in `error`.
  Two tests pin it: the reason reaches the caller, and the log names the datasource. **712 tests**.

v3.23.0 30/Nov/2026 Google sign-in, as a third provider behind the same door
  GitHub and Entra already went through `complete_oauth_sign_in`: a state issued to this browser,
  a nonce when the provider answers an OIDC identity token, an identity, then `nyx_user` alone
  deciding what may be opened. Google becomes the third caller of that function instead of a route
  of its own.
  What was there was not that: `POST /cred/login_google` used `oauth2client` (abandoned in 2018) and
  a `client_secret.json` on disk, checked no `state`, and had no button in the console. It is gone,
  with the dependency.
  `lib/google_oauth.py` reads Google's answers and refuses what cannot be trusted: audience, issuer
  (`accounts.google.com`, both forms), validity window, the browser's nonce, and `email_verified` —
  an address Google did not verify is one the person typed, and matching it would hand them an
  account by naming its address. Any Google account is accepted; `GOOGLE_UNKNOWN_ACCOUNTS` decides
  what an identity with no account gets. **736 tests**.

v3.23.1 12/Dec/2026 A session says when it ends, so the console can sign out by itself
  `finalize_login` publishes `cred.expires_at` — epoch seconds, UTC — with the token: the moment
  Redis drops the key under `nyx_tok_<token>`, computed from `state.TOKEN_TTL_SECONDS`, the same
  constant the TTL itself is set from. The 24 hours were written out in four places in
  `routes/auth.py`; they have one home now.
  The console schedules its own sign-out from that number, and its route guard refuses a page whose
  token is past it, so a session that has run out ends on the sign-in screen with the session-lost
  message instead of a frame whose every call answers `UNKNOWN_TOKEN`. A client that ignores the
  field keeps the previous behaviour: the refusal of the first call still ends the session.
  One test pins the number to the TTL Redis was given — a second opinion there would either throw a
  signed-in user back to the form while the token was good, or leave it on a dead screen.
  **737 tests**.

v3.23.2 13/Dec/2026 The login publishes the kaoto cookie the designer's guard reads
  `kaoto_guard.conf` (deployment repository) reads `nyx_kaoto` first and falls back to
  `nyx_kibananyx`, but nothing ever set the first one: `setACookie` iterated `nodered, anaconda,
  cerebro, grafana, kibana, logs, amqc, redis`. An account carrying the `kaoto` privilege therefore
  reached `/kaoto/` only if its browser happened to hold `nyx_kibananyx` from an earlier Kibana
  visit, and a fresh sign-in answered `403 Forbidden` with nothing in the nginx or the API log.
  `kaoto` joins the list: the cookie is set for the accounts that hold the privilege, and only for
  those, since it is what nginx reads to open the location.
  One test asserts the cookie is absent without the privilege and present with it.
  **738 tests**.

v3.23.3 18/Dec/2026 Kibana dashboard URL: Kibana 9 reads the panels from the saved object
  `compute_kibana_url` wrote the Kibana 6/7 URL state, `/app/kibana#/dashboard/<id>?_a=(...,panels:!(...))`.
  Kibana 9 loads a dashboard's panels from its saved object, but the stale `panels` entry still
  wins: every panel answered "missing argument: [esaggs] > [indexPatternLoad] >
  indexPatternLoad requires the \"id\" argument", so "Ouvrir dans Kibana" from the application's
  configuration panel opened a grid of red panels. The URL is now the modern
  `/app/dashboards#/view/<id>?embed=true&_g=(...)` (period and refresh) plus
  `&_a=(filters:!(),query:...)` carrying the saved search; the short URL is unchanged.
  The console writes the same URL in `utils/kibanaUrl.js` and `KibanaEditor`.
  **738 tests**.

v3.23.4 18/Dec/2026 Kibana dashboard in another space: the `s/<space>` prefix is computed again
  Kibana 9 stores a saved object's spaces in `namespaces` (an array, `['default']` when
  unassigned) and no longer in the old `namespace` string. `compute_kibana_url` only read
  `namespace`, so a dashboard in another space got a URL without `s/<space>` — for both `url` and
  `shorturl`: the console asked the default space for a dashboard it does not hold. The space is
  read from `namespaces` (with `namespace` kept as a fallback for older saved objects).
  **740 tests**.

v3.23.5 20/Dec/2026 Slim the API image: the build toolchain no longer ships with the runtime
  `Dockerfile7` installed `gcc`, `libc-dev`, `g++`, `libffi-dev`, `libxml2` and `unixodbc-dev`
  with a plain `apk add` and never removed them — 246 MB of the 996 MB image — and pip kept its
  download cache (`pip install` without `--no-cache-dir`). They are now a `--virtual .build-deps`
  set deleted in the same RUN as the install; `unixodbc` and `libxml2` remain as runtime libraries
  for pyodbc and lxml. Same code, same routes: `nyx_rest_helper` inherits the image and shrinks
  with it. **740 tests**.

v3.23.6 22/Dec/2026 A SQL record with a NULL date or timestamp is readable again
  `GET /pg_generic/<table>/<col>/<key>` called `.isoformat()` on every column typed date or
  timestamp without checking for NULL; the `AttributeError` landed in the `except`, which answered
  `unable to read record` with `data: null`. On `airport_flight` a departure has no arrival time
  and an arrival no departure time, so every row carried a NULL timestamp and no record detail
  opened in the console. A NULL now comes back as `null`, with its `_$type` beside it; the same
  guard is in the SQL Server branch. **742 tests**.

v3.23.7 23/Dec/2026 Short URL only for Kibana: the long URL, its query and the dashboard export are gone
  The console now uses only a Kibana screen's short URL (`config.shorturl`): `compute_kibana_url`
  computes that URL alone and no longer reads the dashboard's saved query to write
  `_a=(filters:!(),query:…)`; `clean_kibana_url` and `clean_kibana_url_0` (query injection and the
  old iframe embed clean-up, unused) are removed, and `computeMenus` leaves the legacy `config.url`
  field untouched instead of rewriting it.
  The dashboard export chain goes with it, since the console's search bar was the only button that
  triggered it: `POST /api/v1/kibana_load`, `common.kibanaData`, the `REST_LOAD_KIBANA` consumer and
  its `kibana_indices` allowlist in `nyx_rest_helper` / `lib/export_authz.py`, and the queue in
  `lib/amq_destinations.py`. **720 tests**.

v3.23.8 26/Dec/2026 Report tasks visible again to the account that ran them
  `common.filterReports` compared the record owner with `creds.user.user`, the legacy alias;
  tasks submitted from a console session carry the account as `creds.user.id` (the field the
  console's own query filters on). For a non-admin account such as `supervisor`, the Tasks screen
  therefore received the matching hits but an empty `records` list: the optimistic "Waiting" row
  stayed a spinner and never became `Finished`, while an administrator saw the same task normally.
  The filter reads `id` first and falls back to the legacy `user` field. **721 tests**.

v3.23.9 26/Dec/2026 The status route tells a validating service whose session it is
  `GET /api/v1/status` now returns the authenticated caller's `id`, `login`, `privileges`
  and `filters` beside the health fields (never the password hash or phone). Downstream
  services that only use it as a token check — `nyx_airport_ui` validates every `/api/*`
  request there — can apply the user's filters to their own screens and mutations without a
  second lookup. **722 tests**.
"""

import json
import importlib
import threading
import logging

import redis
from flask import Flask, Blueprint, url_for
from flask_cors import CORS
from flask_restx import Api
from logstash_async.handler import AsynchronousLogstashHandler
from amqstompclient import amqstompclient
from elasticsearch import Elasticsearch as ES

from config import settings
from common import getELKVersion
from log_setup import MultiProcessTimedRotatingFileHandler
import state

# ---------------------------------------------------------------------------
# Initialise state constants from settings
# ---------------------------------------------------------------------------
state.COOKIESECURE = True
state.WELCOME = settings.WELCOMEMESSAGE
state.ICON = settings.ICON
state.PRIVACY_CONTROLLER = settings.PRIVACY_CONTROLLER
state.PRIVACY_ADDRESS = settings.PRIVACY_ADDRESS
state.PRIVACY_CONTACT = settings.PRIVACY_CONTACT
state.OUTPUT_FOLDER = settings.OUTPUT_FOLDER
state.OUTPUT_URL = settings.OUTPUT_URL

if not settings.COOKIESECURE:
    state.COOKIESECURE = False

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(module)s - %(funcName)s: %(message)s',
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger()

lshandler = None
if settings.USE_LOGSTASH:
    logger.info("Adding logstash appender")
    lshandler = AsynchronousLogstashHandler("logstash", 5001, database_path='logstash_test.db')
    lshandler.setLevel(logging.ERROR)
    logger.addHandler(lshandler)

# Three gunicorn workers share this file: the handler serialises the rollover, see log_setup.py.
handler = MultiProcessTimedRotatingFileHandler(
    "logs/nyx_rest_api.log", when="d", interval=1, backupCount=30
)
logFormatter = logging.Formatter(
    '%(asctime)s.%(msecs)03d %(levelname)s %(module)s - %(funcName)s: %(message)s'
)
handler.setFormatter(logFormatter)
logger.addHandler(handler)

logger.info("Starting...")
logger.info("REST API %s" % state.VERSION)

if not settings.COOKIESECURE:
    logger.warning("Cookie set to unsecure !!!!!!!!!!!!!!!!")

# ---------------------------------------------------------------------------
# Flask + Flask-RESTX app setup
# ---------------------------------------------------------------------------
app = Flask(__name__, static_folder='temp', static_url_path='/temp')

# The client answers with `ObjectApiResponse` (see `es_params.unwrap_response`): every route that
# returns a document or a search result would otherwise fail at serialisation time, with a 500
# that carries no trace of the query behind it. Flask keeps its own handler for everything that
# is not an Elasticsearch response.
from es_params import unwrap_response as _unwrap_response  # noqa: E402

_flask_json_default = app.json.default


def _json_default(obj):
    try:
        return _unwrap_response(obj)
    except TypeError:
        return _flask_json_default(obj)


app.json.default = _json_default
blueprint = Blueprint('api', __name__, url_prefix='')


class Custom_API(Api):
    @property
    def specs_url(self):
        return url_for(self.endpoint('specs'), _external=False)


api = Custom_API(
    blueprint, doc='/api/doc/', version='1.0',
    title='Nyx Rest API', description='Nyx Rest API',
)

app.register_blueprint(blueprint)
name_space = api.namespace('api/v1', description='Main APIs')

# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------
# `CORS(app)` reflected every `Origin` back, which let any page on the internet read a cross-origin
# answer: the console is served from the same origin as this API and needs no header at all, so the
# default is now nothing. A deployment that really has another origin (a separate dashboard host)
# declares it in `CORS_ALLOWED_ORIGINS`, comma separated; there is no wildcard form.
cors_origins = [origin.strip() for origin in settings.CORS_ALLOWED_ORIGINS.split(",") if origin.strip()]
if cors_origins:
    CORS(app, resources={r"/api/*": {"origins": cors_origins}})
    logger.info("CORS allowed for %s", cors_origins)
else:
    logger.info("CORS disabled (no origin declared in CORS_ALLOWED_ORIGINS)")


# ---------------------------------------------------------------------------
# Redis
# ---------------------------------------------------------------------------
logger.info("Starting redis connection")
logger.info(f"IP=>{settings.REDIS_IP}<")
state.redisserver = redis.Redis(host=settings.REDIS_IP, port=6379, db=0)

# ---------------------------------------------------------------------------
# Register route modules
# ---------------------------------------------------------------------------
from routes.misc import register as register_misc
from routes.auth import register as register_auth
from routes.files import register as register_files
from routes.data import register as register_data
from routes.configio import register as register_configio
from routes.health import register as register_health
from routes.reports import register as register_reports
from routes.mass_delete import register as register_mass_delete

register_misc(app, api, name_space)
register_auth(api, name_space)
register_files(app, api, name_space)
register_data(app, api, name_space)
register_mass_delete(app, api, name_space)
register_configio(app, api, name_space)
register_health(app, api, name_space)
register_reports(api, name_space)

# ---------------------------------------------------------------------------
# AMQC message handler
# ---------------------------------------------------------------------------
def messageReceived(destination, message, headers):
    if "LOGOUT_EVENT" in destination:
        if message in state.tokens:
            del state.tokens[message]
    elif "NYX_LAMBDA_RESTAPI" in destination:
        with state.restapiresultslock:
            state.restapiresults.append(json.loads(message))
    else:
        logger.error("Unknown destination %s" % destination)


server = {
    "ip": settings.AMQC_URL,
    "port": settings.AMQC_PORT,
    "login": settings.AMQC_LOGIN,
    "password": settings.AMQC_PASSWORD,
}
state.conn = amqstompclient.AMQClient(
    server,
    {"name": state.MODULE, "version": state.VERSION, "lifesign": "/topic/NYX_MODULE_INFO"},
    ['/topic/LOGOUT_EVENT', '/topic/NYX_LAMBDA_RESTAPI'],
    callback=messageReceived,
)

# ---------------------------------------------------------------------------
# Elasticsearch / OpenSearch
# ---------------------------------------------------------------------------
logger.info(settings.ELK_SSL)

host = settings.elk_host()
if settings.ELK_SSL:
    state.es = ES(
        hosts=[host],
        basic_auth=(settings.ELK_LOGIN, settings.ELK_PASSWORD),
        verify_certs=False,
        ssl_show_warn=False,
    )
else:
    state.es = ES(hosts=[host])

# ---------------------------------------------------------------------------
# Background thread (API call history + life-sign)
# ---------------------------------------------------------------------------
from es_helpers import handleAPICalls, refresh_translations

thread = threading.Thread(target=handleAPICalls)
thread.start()

state.elkversion = getELKVersion(state.es)
if state.elkversion < 7:
    # Refuse to run rather than degrade: the routes no longer carry a `doc_type` fallback, so a
    # 6.x cluster would answer 400s on every read and write instead of one clear message here.
    logger.error("Elasticsearch %s is not supported: 7.0 or later is required.",
                 state.elkversion)
    raise SystemExit(1)
logger.info("Elasticsearch %s", state.elkversion)
refresh_translations()

# ---------------------------------------------------------------------------
# Client extensions
# ---------------------------------------------------------------------------
# They are declared, not discovered. `lib/` used to be scanned for any file whose name contained
# "ext" and its `config()` was called with the API, the broker and the cluster: dropping a file
# there mounted routes, with no authentication of its own — that is how the WOOP module answered
# unauthenticated Onfleet calls in production for two years (it now lives in `extensions/`, see
# extensions/README.md). A failure to load is an error, not an `info` line.
logger.info("Loading declared extensions (%s)", settings.EXT_MODULES or "none")
logger.info("==============================")

from middleware import token_required

for module_name in [name.strip() for name in settings.EXT_MODULES.split(",") if name.strip()]:
    qualified = module_name if "." in module_name else "extensions." + module_name
    logger.info("Importing extension %s", qualified)
    try:
        module = importlib.import_module(qualified)
        module.config(api, state.conn, state.es, state.redisserver, token_required)
    except Exception:
        logger.error("Unable to load the extension %s", qualified, exc_info=True)

# ---------------------------------------------------------------------------
# Gunicorn / direct run
# ---------------------------------------------------------------------------
if __name__ != '__main__':
    gunicorn_logger = logging.getLogger("gunicorn.error")
    logger.handlers = gunicorn_logger.handlers
    logger.setLevel(gunicorn_logger.level)
    if lshandler is not None:
        logger.info("ADDING LOGSTASH HANDLER")
        gunicorn_logger.addHandler(lshandler)

if __name__ == '__main__':
    logger.info(f"AMQC_URL          :{settings.AMQC_URL}")
    app.run(threaded=False, host='0.0.0.0', port=5001)
