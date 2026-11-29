"""Suppression en masse : ce que la route envoie au moteur, et à qui elle le permet.

La console ne supprimait qu'une ligne à la fois ; le bouton « supprimer la sélection » en envoie
plusieurs. Ce qui est testé ici est le **câblage** : les garde-fous de la suppression simple
(droit sur l'index, administrateur sur les index qui portent les droits), l'index que chaque
ligne porte quand l'écran est un joker, et le compte rendu par ligne quand une suppression
échoue — sans quoi l'interface annonce six lignes supprimées sur sept.
"""

import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sources"))

from route_harness import RouteTestCase, HAVE_ROUTE_DEPS   # noqa: E402

if HAVE_ROUTE_DEPS:
    import routes.mass_delete as mass_delete_routes         # noqa: E402
else:                                                       # pragma: no cover
    mass_delete_routes = None


@unittest.skipUnless(mass_delete_routes is not None, "routes.mass_delete non importable")
class ElasticMassDeleteTests(RouteTestCase):
    route_modules = (mass_delete_routes,)
    documents = {
        "airport_alert-2026.11": {"1": {"site": "A"}, "2": {"site": "B"}, "3": {"site": "C"}},
        "nyx_user": {
            "alice@example.com": {"login": "alice@example.com", "privileges": ["YUL"]},
            "bob@example.com": {"login": "bob@example.com", "privileges": ["admin"]},
        },
    }

    def setUp(self):
        super().setUp()
        self.alice = self.login_as("alice@example.com", ["YUL"])
        self.admin = self.login_as("bob@example.com", ["admin"])

    def _delete(self, index, records, token):
        return self.call("post", "/api/v1/mass_delete/" + index, token,
                         body={"records": records})

    def test_one_delete_line_per_record(self):
        code, body, _ = self._delete(
            "airport_alert-2026.11",
            [{"_index": "airport_alert-2026.11", "_id": "1"},
             {"_index": "airport_alert-2026.11", "_id": "2"}],
            self.alice)
        self.assertEqual(body["error"], "")
        self.assertEqual(body["deleted"], 2)
        self.assertEqual(self.es.bulk_operations,
                         [[{"delete": {"_index": "airport_alert-2026.11", "_id": "1"}},
                           {"delete": {"_index": "airport_alert-2026.11", "_id": "2"}}]],
                         "une seule requête, une ligne par document")

    def test_a_wildcard_screen_carries_each_index(self):
        # L'écran liste `nyx_apicalls-*` : chaque ligne vit dans son index daté, et un `_bulk`
        # sans `_index` serait appliqué au joker — que le cluster refuse.
        code, body, _ = self._delete(
            "nyx_apicalls-*",
            [{"_index": "nyx_apicalls-2026.11.28", "_id": "a"},
             {"_index": "nyx_apicalls-2026.11.29", "_id": "b"}],
            self.alice)
        self.assertEqual(body["deleted"], 2)
        sent = self.es.bulk_operations[0]
        self.assertEqual([line["delete"]["_index"] for line in sent],
                         ["nyx_apicalls-2026.11.28", "nyx_apicalls-2026.11.29"])

    def test_a_refused_line_is_reported_and_not_counted(self):
        self.es.bulk_status[("airport_alert-2026.11", "2")] = 403
        code, body, _ = self._delete(
            "airport_alert-2026.11",
            [{"_index": "airport_alert-2026.11", "_id": "1"},
             {"_index": "airport_alert-2026.11", "_id": "2"}],
            self.alice)
        self.assertEqual(body["error"], "partial")
        self.assertEqual(body["deleted"], 1)
        self.assertEqual([f["id"] for f in body["failed"]], ["2"])

    def test_a_missing_line_counts_as_deleted(self):
        # La ligne a disparu entre l'affichage et le clic : elle est partie, c'est le résultat
        # demandé, et la compter comme un échec ferait douter d'un travail fait.
        self.es.bulk_status[("airport_alert-2026.11", "1")] = 404
        code, body, _ = self._delete("airport_alert-2026.11",
                                     [{"_index": "airport_alert-2026.11", "_id": "1"}], self.alice)
        self.assertEqual(body["error"], "")
        self.assertEqual(body["deleted"], 1)

    def test_an_account_is_not_deletable_in_bulk_by_a_non_admin(self):
        code, body, _ = self._delete("nyx_user", [{"_index": "nyx_user", "_id": "alice@example.com"}],
                                     self.alice)
        self.assertEqual(body["error"], "Not Allowed")
        self.assertEqual(self.es.bulk_operations, [], "rien ne doit partir vers le cluster")

    def test_an_admin_can_delete_accounts(self):
        code, body, _ = self._delete("nyx_user", [{"_index": "nyx_user", "_id": "alice@example.com"}],
                                     self.admin)
        self.assertEqual(body["error"], "")
        self.assertEqual(body["deleted"], 1)

    def test_an_anonymous_call_is_refused_before_anything_else(self):
        code, body, _ = self.call("post", "/api/v1/mass_delete/airport_alert-2026.11",
                                  None, body={"records": [{"_index": "airport_alert-2026.11", "_id": "1"}]})
        self.assertEqual(body["error"], "NO_TOKEN")
        self.assertEqual(self.es.bulk_operations, [])

    def test_an_empty_selection_is_a_client_error(self):
        code, body, _ = self._delete("airport_alert-2026.11", [], self.alice)
        self.assertEqual(code, 400)


@unittest.skipUnless(mass_delete_routes is not None, "routes.mass_delete non importable")
class PostgresMassDeleteTests(unittest.TestCase):
    """Un seul aller-retour, une seule transaction, une instruction par clé."""

    def setUp(self):
        self.executed = []
        self.committed = 0

        class Cursor:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def execute(self, query, params):
                self_outer.executed.append((query, params))

        self_outer = self

        class Connection:
            def cursor(self):
                return Cursor()

            def commit(self):
                self_outer.committed += 1

            def rollback(self):
                pass

        self.connection = Connection()

    def _post(self, keys):
        from flask import Flask
        import flask_restx
        app = Flask(__name__)
        api = flask_restx.Api(app)
        name_space = api.namespace("api/v1", description="test")
        # The route requires a token; the harness for it is the Elasticsearch class above, so
        # this one mounts the route with the check removed and bears on the SQL alone.
        with mock.patch.object(mass_delete_routes, "token_required", lambda *a, **k: (lambda f: f)):
            mass_delete_routes.register(app, api, name_space)
        client = app.test_client()
        return client.post("/api/v1/pg_mass_delete/%s/%s" % ("pg_users", "id"),
                           json={"keys": keys})

    def test_every_key_is_deleted_in_one_transaction(self):
        with mock.patch.object(mass_delete_routes.db_postgres, "get_postgres_connection",
                               return_value=self.connection), \
                mock.patch.object(mass_delete_routes, "can_use_indice", lambda *a, **k: (True, {}, None)), \
                mock.patch.object(mass_delete_routes, "requires_admin_for_write", lambda index: False), \
                mock.patch.object(mass_delete_routes, "send_event", lambda **kwargs: None):
            response = self._post(["1", "2", "3"])

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["deleted"], 3)
        self.assertEqual(len(self.executed), 3, "une instruction par clé")
        self.assertEqual(self.committed, 1, "une seule validation")
