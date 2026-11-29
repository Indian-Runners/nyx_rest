"""The body is passed as keyword arguments, and stays that way.

`elasticsearch-py` 8 deprecates `body=` and removes it in the 9.x client, so every call site
passes the body's keys as named arguments (`es.search(query=…, size=…)`). Two things are tested
here: that the translation keeps the request identical, and that no call site drifts back to
`body=` — which would keep working today and break on the next client, one release away.
"""

import ast
import sys
import unittest
from pathlib import Path

SOURCES = Path(__file__).resolve().parents[1] / "sources"
sys.path.insert(0, str(SOURCES))

from es_params import search_kwargs  # noqa: E402

# Methods of the client that used to take `body` as their second argument.
BODY_METHODS = {"search", "count", "index", "update", "bulk", "clear_scroll", "delete_by_query",
                "scroll", "get", "delete", "msearch", "create", "update_by_query"}


class SearchKwargsTest(unittest.TestCase):
    def test_the_body_becomes_the_arguments(self):
        self.assertEqual(search_kwargs({"size": 1, "query": {"match_all": {}}}),
                         {"size": 1, "query": {"match_all": {}}})

    def test_the_renamed_keys_take_the_client_name(self):
        kwargs = search_kwargs({
            "query": {"match_all": {}},
            "aggs": {"by_day": {"terms": {"field": "day"}}},
            "from": 20,
            "_source": ["login"],
            "_source_includes": "log*",
        })
        self.assertEqual(sorted(kwargs), ["aggregations", "from_", "query", "source", "source_includes"])
        self.assertEqual(kwargs["aggregations"], {"by_day": {"terms": {"field": "day"}}})

    def test_a_body_that_travelled_as_json_text_is_decoded(self):
        # `loadData` used to `json.dumps` its query and hand the text to the client; handing that
        # text to `document=`/`query=` would index the text instead of the query.
        self.assertEqual(search_kwargs('{"size": 2}'), {"size": 2})

    def test_an_empty_body_asks_for_nothing(self):
        self.assertEqual(search_kwargs(None), {})
        self.assertEqual(search_kwargs({}), {})


class NoBodyParameterTest(unittest.TestCase):
    """A guard, not a feature: `body=` must not come back."""

    def _offenders(self):
        found = []
        for path in sorted(SOURCES.rglob("*.py")):
            tree = ast.parse(path.read_text())
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                name = ast.unparse(node.func).rsplit(".", 1)[-1]
                if name not in BODY_METHODS:
                    continue
                for keyword in node.keywords:
                    if keyword.arg in ("body", "ignore"):
                        found.append(f"{path.relative_to(SOURCES)}:{node.lineno} {name}({keyword.arg}=…)")
        return found

    def test_no_call_site_passes_a_raw_body(self):
        offenders = self._offenders()
        self.assertEqual(offenders, [],
                         "elasticsearch-py 8 deprecates body= and ignore=, and 9 removes them: "
                         "pass the keys as named arguments (es_params.search_kwargs) and "
                         "es.options(ignore_status=…) instead")


if __name__ == "__main__":
    unittest.main()
