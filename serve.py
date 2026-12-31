"""Runs the demo on your computer: python3 serve.py"""

import json
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "src"))

import api


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/api/simulate":
            return super().do_GET()
        try:
            status, data = 200, api.simulate(dict(parse_qsl(url.query)))
        except ValueError as error:
            status, data = 400, {"error": str(error)}
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def make_server(port):
    # 127.0.0.1 keeps it on this computer.
    return ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=HERE / "site/public"))


if __name__ == "__main__":
    print("Open http://localhost:8787 (Ctrl+C to stop)")
    try:
        make_server(8787).serve_forever()
    except KeyboardInterrupt:
        pass
