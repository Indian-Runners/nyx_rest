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

from es_params import as_dict, search_kwargs, unwrap_response  # noqa: E402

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


class NoPositionalArgumentsTest(unittest.TestCase):
    """A guard against the other half of the same trap.

    `elasticsearch-py` 8 refuses positional arguments on the API methods — `es.get("nyx_app",
    id=…)` and `es.indices.get_mapping("nyx_app")` raised `TypeError` where the OpenSearch client
    accepted them, which took the Activity, Lambda and every Postgres-backed page down with a
    500 the moment the client changed. The methods must be called with keywords.
    """

    CLIENTS = {"es", "state.es", "es_client", "elk", "self.es"}
    METHODS = {"get", "search", "index", "update", "delete", "bulk", "count", "msearch",
               "scroll", "clear_scroll", "exists", "get_source", "get_mapping", "create",
               "delete_by_query", "update_by_query", "msearch_template", "field_caps"}

    def test_no_call_passes_its_arguments_by_position(self):
        found = []
        for path in sorted(SOURCES.rglob("*.py")):
            tree = ast.parse(path.read_text())
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call) or not node.args:
                    continue
                if not isinstance(node.func, ast.Attribute):
                    continue
                if node.func.attr not in self.METHODS:
                    continue
                owner = ast.unparse(node.func.value)
                if owner in self.CLIENTS or (owner in self.CLIENTS and ".indices" in owner) \
                        or owner.split(".")[0] in {"es", "state"} and ("es" == owner.split(".")[-1]
                                                                     or ".indices" in owner):
                    found.append(f"{path.relative_to(SOURCES)}:{node.lineno} {ast.unparse(node)[:80]}")
        self.assertEqual(found, [], "elasticsearch-py 8 refuses positional arguments: "
                                    "pass index=…, id=…, searches=… by keyword")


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


class AsDictTest(unittest.TestCase):
    """`ObjectApiResponse` is not a dict *and not a Mapping*: `isinstance(x, dict)` is false."""

    class Response:
        body = {"_id": "bvgtt", "_source": {"title": "EnergyVolsem"}}

    def test_the_body_is_unwrapped(self):
        self.assertEqual(as_dict(self.Response()).get("_source")["title"], "EnergyVolsem")

    def test_a_plain_dictionary_is_returned_unchanged(self):
        body = {"_id": "x"}
        self.assertIs(as_dict(body), body)

    def test_the_real_response_class_is_not_a_dict(self):
        # The guard this test exists for: if the transport ever starts returning real dicts, the
        # `isinstance` checks in the routes would be harmless — and this assertion fails first,
        # telling the next reader that the unwrapping is no longer needed.
        from elastic_transport import ObjectApiResponse
        self.assertFalse(issubclass(ObjectApiResponse, dict),
                         "ObjectApiResponse became a dict: as_dict/isinstance guards can go")


class UnwrapResponseTest(unittest.TestCase):
    """`ObjectApiResponse` serialises to nothing: Flask answered a bare 500 on module details."""

    class Response:
        body = {"_id": "x", "_source": {"module": "DataNode1"}}

    def test_the_parsed_body_is_what_the_caller_gets(self):
        self.assertEqual(unwrap_response(self.Response()), {"_id": "x", "_source": {"module": "DataNode1"}})

    def test_anything_else_is_left_to_flasks_own_handlers(self):
        with self.assertRaises(TypeError):
            unwrap_response(object())

    def test_the_application_installs_it_on_its_json_provider(self):
        # A guard: without this line every route that returns a document fails at serialisation.
        source = (SOURCES / "nyx_rest_api_plus.py").read_text()
        self.assertIn("app.json.default = _json_default", source)


if __name__ == "__main__":
    unittest.main()


class RouteRegistrationTest(unittest.TestCase):
    """A route module that is written but never registered is a feature that answers 404.

    That is exactly what happened with `routes/mass_delete.py`: the module, its tests and its
    endpoints existed, the changelog announced them, and the application never called its
    `register()` — so the deployed route answered 404 and nothing in the suite noticed.
    """

    def test_every_route_module_is_imported_and_registered(self):
        main = (SOURCES / "nyx_rest_api_plus.py").read_text()
        modules = sorted(p.stem for p in (SOURCES / "routes").glob("*.py")
                         if p.stem != "__init__")
        missing = [name for name in modules
                   if "from routes.%s import register as register_%s" % (name, name) not in main
                   or "register_%s(app, api, name_space)" % name not in main
                   and "register_%s(api, name_space)" % name not in main]
        self.assertEqual(missing, [], "modules de route non enregistrés dans l'application")


if __name__ == "__main__":
    unittest.main()
