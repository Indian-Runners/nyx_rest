"""The request body, rebuilt from the arguments the real client takes.

`elasticsearch-py` 8 wants the body's keys as named arguments — `query=`, `size=`, `sort=`,
`aggs=` is `aggregations=`, `_source=` is `source=` — and `body=` is deprecated. The fakes in
these tests assert on what was *asked of the cluster*, so they rebuild the body from whichever
spelling the code under test used, in the vocabulary of the request (`aggs`, `_source`, `from`),
which is what the assertions read.

A fake that only accepted `body=` would fail with `TypeError` the day a call site stops passing
it; a fake that silently ignored the named arguments would pass a test on a query that was
never sent.
"""

# Named arguments that are part of the request body, and the request-side name for those the
# client renamed.
_NAMED = ("query", "size", "sort", "aggregations", "source", "from_", "highlight",
          "track_total_hits", "min_score", "post_filter", "search_after", "fields", "runtime_mappings")

_RENAMES = {"aggregations": "aggs", "source": "_source", "from_": "from"}


def as_body(kwargs):
    """`{"body": …, "query": …, "size": …}` -> the request body as one dictionary."""
    args = dict(kwargs)
    body = dict(args.pop("body", None) or {})
    for key in list(args):
        if key in _NAMED:
            body[_RENAMES.get(key, key)] = args.pop(key)
    return body
