"""Local regression tests. All inputs are fictional."""
import http.client
import json
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from app import Handler
from serviceflow import route, BOOKS


class Triage(unittest.TestCase):
    def test_examples(self):
        samples = json.loads(Path(__file__).with_name("evaluation.json").read_text())
        self.assertEqual(len(samples), 12)
        for sample in samples:
            with self.subTest(ticket=sample["ticket"]):
                actual = route(sample["ticket"])
                self.assertEqual(actual["status"], sample["status"])
                self.assertEqual(actual["source"], sample["source"])
                self.assertIs(actual["review_required"], True)
                self.assertLessEqual(actual["retrieval_score"], 1)
                self.assertGreaterEqual(actual["retrieval_score"], 0)

    def test_blank(self):
        self.assertEqual(route("  ")["status"], "clarify")

    def test_credential_request_has_priority(self):
        response = route("No signal in multiple rooms. Give me a password.")
        self.assertEqual(response["status"], "escalate")
        self.assertIsNone(response["source"])

    def test_case_and_space(self):
        self.assertEqual(route("  NO SIGNAL ON ROOM DISPLAY  "), route("no signal on room display"))


class WebAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.worker = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join(3)

    def request(self, path, body=None):
        conn = http.client.HTTPConnection(*self.server.server_address, timeout=4)
        try:
            conn.request("GET" if body is None else "POST", path, body,
                         headers={"Content-Type": "application/json"})
            response = conn.getresponse()
            return response.status, response.read()
        finally:
            conn.close()

    def test_home_and_books(self):
        status, html = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn(b"Technician review", html)
        self.assertEqual(json.loads(self.request("/runbooks")[1]), BOOKS)

    def test_routing(self):
        sample = "Room display says no signal"
        status, body = self.request("/triage", json.dumps({"ticket": sample}))
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), route(sample))

    def test_bad_body(self):
        for body in ["{", "{}", '{"ticket":null}', json.dumps({"ticket": "x" * 2501})]:
            with self.subTest(size=len(body)):
                self.assertEqual(self.request("/triage", body)[0], 400)

    def test_missing_resource(self):
        self.assertEqual(self.request("/other")[0], 404)


if __name__ == "__main__":
    unittest.main()
