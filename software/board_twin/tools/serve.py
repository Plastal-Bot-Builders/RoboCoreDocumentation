#!/usr/bin/env python3
"""Serves web/ on this computer, with the browser's caching off.

    python3 tools/serve.py [port]        then open http://localhost:8695 in Chrome or Edge

Plain `python3 -m http.server` also works, but it sends no caching rule, so Chrome keeps its own copy of each file for
a day or more. After an edit (or a `git pull`) the page then runs old scripts against the new HTML: a new button never
shows, and nothing says why. This server tells the browser to keep nothing, so a reload always shows the files on disk.
"""
import functools
import http.server
import pathlib
import sys

WEB = pathlib.Path(__file__).resolve().parent.parent / "web"


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8695
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=str(WEB)))
    print(f"RoboCore board test on http://localhost:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
