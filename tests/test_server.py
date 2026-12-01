import json
import os
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from app.server import Handler

class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.file = Path(self.tmp.name) / "services.json"
        self.file.write_text('[{"name":"demo","status":"degraded","owner":"ops"}]')
        self.env = patch.dict(os.environ, {"STATUS_FILE": str(self.file)})
        self.env.start()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()
    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.env.stop()
        self.tmp.cleanup()
    def get(self, path):
        return urlopen("http://127.0.0.1:%d%s" % (self.server.server_port,path))
    def test_dashboard_and_api(self):
        self.assertIn(b"AlpineOps", self.get("/").read())
        self.assertEqual(json.load(self.get("/api/services"))[0]["status"], "degraded")
    def test_metrics(self):
        self.assertIn(b'alpineops_services{state="degraded"} 1',self.get("/metrics").read())
    def test_invalid_config_fails_readiness_but_keeps_liveness(self):
        self.file.write_text("invalid")
        with self.assertRaises(HTTPError) as err: self.get("/readyz")
        self.assertEqual(err.exception.code,503)
        self.assertEqual(self.get("/healthz").status,200)
    def test_invalid_status_rejected(self):
        self.file.write_text('[{"name":"demo","status":"unknown","owner":"ops"}]')
        with self.assertRaises(HTTPError) as err: self.get("/api/services")
        self.assertEqual(err.exception.code,503)
    def test_missing_route(self):
        with self.assertRaises(HTTPError) as err: self.get("/unknown")
        self.assertEqual(err.exception.code,404)

if __name__ == "__main__": unittest.main()
