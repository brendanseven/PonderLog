"""PonderLog in its own native window. Run `.venv/bin/python app.py` or open PonderLog.app."""
import threading

import webview

import ponderlog

server = ponderlog.serve(port=0, open_browser=False)  # port 0: any free port, so it never clashes
threading.Thread(target=server.serve_forever, daemon=True).start()

window = webview.create_window(
    "PonderLog", f"http://127.0.0.1:{server.server_address[1]}",
    width=1100, height=800, min_size=(420, 500),
)
webview.start()
