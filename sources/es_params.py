"""The query body, as the keyword arguments `elasticsearch-py` 8 wants.

`body={...}` is deprecated in the 8.x client and removed in the 9.x one, so every call site
passes the body's keys as named arguments instead. Most of those bodies are built up in code
(aggregations, filters appended to `query`), so the translation lives in one small function
rather than being spelled out at each of the two dozen call sites.

Only the renames are listed: any other key is forwarded unchanged, because the client's
parameter names follow the request body for everything the API uses (`query`, `size`, `sort`,
`highlight`, `track_total_hits`, …). A key that is *not* in this table and not a parameter of
the client fails loudly at the first request, which is the behaviour we want.
"""

import json

# Body key -> client parameter. The client renamed these when it stopped taking a raw body.
_RENAMES = {
    "_source": "source",
    "_source_includes": "source_includes",
    "_source_excludes": "source_excludes",
    "aggs": "aggregations",
    "from": "from_",
}


def search_kwargs(body):
    """`{"query": …, "size": …}` -> `query=…, size=…`, ready for `es.search(**…)`.

    A body that travelled as JSON text (`json.dumps` before the call, as `loadData` used to
    send it) is decoded first: the client serialises the dictionary itself, and handing it a
    string would index the text of the request instead of the request.
    """
    if isinstance(body, (bytes, str)):
        body = json.loads(body)
    return {_RENAMES.get(key, key): value for key, value in (body or {}).items()}


def unwrap_response(obj):
    """`elasticsearch-py` 8 answers with `ObjectApiResponse`: a Mapping, not a dict.

    It behaves like the dict the OpenSearch client returned — indexing, `get`, iteration — so
    the routes that read it keep working. What does not work is serialisation: `json.dumps`
    refuses it, and Flask therefore answered a bare 500 the moment a route handed a response
    back to the caller (the module details, for instance). Returning `.body` gives the plain
    dictionary the client parsed, which is what the caller expects to receive.
    """
    body = getattr(obj, "body", None)
    if body is None:
        raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")
    return body


def as_dict(response):
    """The plain dictionary behind a client response, or the value itself.

    `ObjectApiResponse` behaves like a dict — indexing, `get`, iteration — but it inherits from
    `ApiResponse`, not from `dict` **and not from `collections.abc.Mapping` either**: every
    `isinstance(x, dict)` written to guard a response is therefore false, quietly, and the branch
    it guards never runs. `load_definition` answered "unknown report" for a definition that was
    read successfully, and `data.py` never returned the `_seq_no` of a write it had made.
    """
    body = getattr(response, "body", None)
    return body if body is not None else response
