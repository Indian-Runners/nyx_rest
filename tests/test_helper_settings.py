"""The settings the queue worker reads at import time.

`nyx_rest_helper.py` builds its Elasticsearch client from `settings` when the module loads, so a
field that disappeared from `config.py` is not a broken feature — it is a process that cannot
start, and nobody notices until someone rebuilds its image. That is exactly what happened with
`ELK_PORT`: declared in the compose files, dropped from the pydantic model, read by the worker.

The module itself is not imported here: its import opens the broker and the cluster, which no unit
test should do. The fields it reads are what these tests pin.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sources"))

try:
    from config import Settings
    CONFIG_IMPORTABLE = True
    IMPORT_ERROR = ""
except Exception as exc:  # missing runtime dependency, as on a bare interpreter
    Settings = None
    CONFIG_IMPORTABLE = False
    IMPORT_ERROR = type(exc).__name__ + ": " + str(exc)[:80]


@unittest.skipUnless(CONFIG_IMPORTABLE, "runtime dependencies missing (" + IMPORT_ERROR + ")")
class SettingsFieldsTest(unittest.TestCase):
    def test_elk_port_is_declared(self):
        self.assertIn("ELK_PORT", Settings.model_fields)
        self.assertIn("ELK_URL", Settings.model_fields)

    def test_elk_port_has_a_default(self):
        # `elasticsearch-py` 8 refuses a URL without a port, so the default has to exist.
        self.assertEqual(Settings.model_fields["ELK_PORT"].default, "9200")


@unittest.skipUnless(CONFIG_IMPORTABLE, "runtime dependencies missing (" + IMPORT_ERROR + ")")
class ElkHostTest(unittest.TestCase):
    """`elk_host()` is the one place that turns `ELK_URL` into a host the client accepts.

    The first rollout of the 8.x client died here and nowhere else: production carries
    `ELK_URL=elasticsearch`, the bare service name of the compose network, and the previous
    client filled in `:9200` where `elasticsearch-py` raises `ValueError: URL must include a
    'scheme', 'host', and 'port' component`. The API then failed to boot and gunicorn reported
    only `Worker failed to boot.`, the worker's own traceback being in the log file.
    """

    def test_a_bare_host_gets_the_default_port(self):
        # The production value, verbatim.
        self.assertEqual(Settings(ELK_URL="elasticsearch").elk_host(), "http://elasticsearch:9200")

    def test_a_bare_host_gets_the_configured_port(self):
        self.assertEqual(Settings(ELK_URL="es.example", ELK_PORT="9300").elk_host(),
                         "http://es.example:9300")

    def test_tls_changes_the_scheme_only(self):
        self.assertEqual(Settings(ELK_URL="elasticsearch", ELK_SSL=True).elk_host(),
                         "https://elasticsearch:9200")

    def test_a_host_that_already_carries_a_port_keeps_it(self):
        self.assertEqual(Settings(ELK_URL="es.example:9300").elk_host(), "http://es.example:9300")

    def test_a_url_that_already_carries_its_scheme_is_used_as_it_is(self):
        # The second case elasticsearch-py rejects is a missing port, so a URL that brings its own
        # scheme is trusted whole — it is the operator's call at that point.
        self.assertEqual(Settings(ELK_URL="https://es.example:9200").elk_host(),
                         "https://es.example:9200")

    def test_surrounding_spaces_are_not_part_of_the_host(self):
        self.assertEqual(Settings(ELK_URL="  elasticsearch\n").elk_host(), "http://elasticsearch:9200")


if __name__ == "__main__":
    unittest.main()
