#!/usr/bin/env python3
"""Serves web/ on this computer for working on the app, with caching off so an edit shows on the next reload.

    python3 tools/serve.py [port]        then open http://localhost:8703
                                         http://localhost:8703/one is the packed single file from tools/build.py,
                                         the exact page the robot serves
"""
import functools
import http.server
import pathlib
import sys

WEB = pathlib.Path(__file__).resolve().parent.parent / "web"


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        packed = WEB.parent / "dist" / "wheel-leg.html"
        if self.path.split("?")[0].split("#")[0] != "/one" or not packed.exists():
            return super().do_GET()
        body = packed.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8703
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=str(WEB)))
    print(f"RoboCore Wheel-Leg app on http://localhost:{port}")
    server.serve_forever()
