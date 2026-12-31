#!/usr/bin/env python3
"""PonderLog: a tiny personal journal. Run `python3 ponderlog.py`, then open http://127.0.0.1:8765"""
import json
import os
import re
import socketserver
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get("PONDERLOG_DATA", Path.home() / "PonderLog"))  # outside the code, so updating or cleaning it can't lose entries
DAY_URL = re.compile(r"^/api/day/(\d{4}-\d{2}-\d{2})$")
CARRY_URL = re.compile(r"^/api/carry/(\d{4}-\d{2}-\d{2})$")
EMPTY = {"todos": [], "schedule": [], "notes": "", "reflection": ""}


def carry(day):
    """{date: entry} for earlier days with a to-do that is unfinished, or was finished on `day` itself."""
    found = {}
    for f in sorted(DATA.glob("????-??-??.json")):
        if f.stem >= day:
            continue
        try:
            entry = json.loads(f.read_bytes())
        except ValueError:
            continue  # one damaged old file must not block today
        if any(not t.get("done") or t.get("doneOn") == day for t in entry.get("todos", [])):
            found[f.stem] = entry
    return found


class Handler(BaseHTTPRequestHandler):
    def parse_request(self):
        """Refuse other host names: a website could point its own at 127.0.0.1 to read the journal (DNS rebinding)."""
        if not super().parse_request():
            return False
        if self.headers.get("Host", "").rsplit(":", 1)[0] in ("127.0.0.1", "localhost"):
            return True
        self.send(403)
        return False

    def send(self, code, body=b"", ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def target(self):
        """(file, default if missing) for an API URL. Exact match or regex only: the path-traversal guard."""
        if self.path == "/api/settings":
            return DATA / "settings.json", {}
        m = DAY_URL.match(self.path)
        return (DATA / f"{m[1]}.json", EMPTY) if m else (None, None)

    def do_GET(self):
        if self.path == "/":
            return self.send(200, (ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
        if m := CARRY_URL.match(self.path):
            return self.send(200, json.dumps(carry(m[1])).encode())
        f, default = self.target()
        if not f:
            return self.send(404)
        self.send(200, f.read_bytes() if f.exists() else json.dumps(default).encode())

    def do_PUT(self):
        f, _ = self.target()
        if not f:
            return self.send(404)
        try:
            entry = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            assert isinstance(entry, dict)
        except Exception:
            return self.send(400)
        DATA.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(f)  # atomic swap so a crash mid-write never corrupts an entry
        self.send(204)

    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    def server_bind(self):
        socketserver.TCPServer.server_bind(self)  # skips HTTPServer's unused DNS lookup, which can stall the app for 35 seconds


def serve(port=8765, open_browser=True):
    server = Server(("127.0.0.1", port), Handler)  # localhost only
    if open_browser:
        webbrowser.open(f"http://127.0.0.1:{port}")
    return server


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"PonderLog running at http://127.0.0.1:{port}  (Ctrl+C to stop)")
    try:
        serve(port).serve_forever()
    except KeyboardInterrupt:
        pass
