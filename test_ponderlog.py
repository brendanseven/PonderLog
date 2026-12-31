import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

os.environ["PONDERLOG_DATA"] = tempfile.mkdtemp()
import ponderlog  # noqa: E402


class PonderLogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ponderlog.serve(port=0, open_browser=False)
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def req(self, path, method="GET", body=None, headers={}):
        r = urllib.request.Request(self.base + path, data=body, method=method, headers=headers)
        try:
            with urllib.request.urlopen(r) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as e:
            return e.code, b""

    def test_empty_day(self):
        status, body = self.req("/api/day/1999-01-01")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), ponderlog.EMPTY)

    def test_round_trip(self):
        entry = {"todos": [{"text": "café ☕", "done": True}], "schedule": [], "notes": "n", "reflection": "r"}
        self.assertEqual(self.req("/api/day/2026-12-07", "PUT", json.dumps(entry).encode())[0], 204)
        self.assertEqual(json.loads(self.req("/api/day/2026-12-07")[1]), entry)

    def test_rejects_bad_input(self):
        self.assertEqual(self.req("/api/day/../../etc", "PUT", b"{}")[0], 404)
        self.assertEqual(self.req("/api/day/2026-12-07", "PUT", b"not json")[0], 400)
        self.assertEqual(self.req("/api/day/2026-12-07", "PUT", b"[]")[0], 400)

    def test_rejects_other_hosts(self):
        for host in ("evil.example", "evil.example:8765", "127.0.0.1.evil.example", ""):
            self.assertEqual(self.req("/api/day/2026-12-07", headers={"Host": host})[0], 403)
            self.assertEqual(self.req("/api/day/2026-12-07", "PUT", b"{}", {"Host": host})[0], 403)
        self.assertEqual(self.req("/", headers={"Host": "localhost:8765"})[0], 200)

    def test_settings_round_trip(self):
        self.assertEqual(json.loads(self.req("/api/settings")[1]), {})
        self.assertEqual(self.req("/api/settings", "PUT", b'{"theme": "neon"}')[0], 204)
        self.assertEqual(json.loads(self.req("/api/settings")[1]), {"theme": "neon"})

    def test_carry(self):
        def day(*todos):
            return {"todos": list(todos), "schedule": [], "notes": "", "reflection": ""}
        open_, done = {"text": "a", "done": False}, {"text": "b", "done": True}
        ticked = {"text": "c", "done": True, "doneOn": "2001-01-09"}
        days = {"2001-01-01": day(open_, done), "2001-01-02": day(done), "2001-01-03": day(ticked),
                "2001-01-09": day(open_), "2001-01-10": day(open_)}
        for d, entry in days.items():
            self.req(f"/api/day/{d}", "PUT", json.dumps(entry).encode())
        damaged = ponderlog.DATA / "2001-01-04.json"
        damaged.write_text("{oops")
        self.addCleanup(damaged.unlink)
        got = json.loads(self.req("/api/carry/2001-01-09")[1])
        self.assertEqual(got, {d: days[d] for d in ("2001-01-01", "2001-01-03")})
        self.assertEqual(self.req("/api/carry/2001-01-09", "PUT", b"{}")[0], 404)

    def test_serves_page(self):
        status, body = self.req("/")
        self.assertEqual(status, 200)
        self.assertIn(b"PonderLog", body)


if __name__ == "__main__":
    unittest.main()
