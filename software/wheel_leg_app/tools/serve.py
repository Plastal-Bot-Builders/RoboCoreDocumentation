#!/usr/bin/env python3
"""Serves web/ on this computer for working on the app, with caching off so an edit shows on the next reload.

    python3 tools/serve.py [port]        then open http://localhost:8703
                                         http://localhost:8703/one is the packed single file from tools/build.py,
                                         the exact page the robot serves
    python3 tools/serve.py --lan         also lets a phone on the same Wi-Fi open it; prints the address to type
                                         (and a code to scan, when the segno package is installed)
"""
import functools
import http.server
import pathlib
import socket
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


def lan_address():
    """This computer's address on the local network, or None when it has no network. Sends nothing."""
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("192.0.2.1", 9))
        return probe.getsockname()[0]
    except OSError:
        return None
    finally:
        probe.close()


if __name__ == "__main__":
    lan = "--lan" in sys.argv[1:]
    numbers = [a for a in sys.argv[1:] if a != "--lan"]
    port = int(numbers[0]) if numbers else 8703
    server = http.server.ThreadingHTTPServer(("0.0.0.0" if lan else "127.0.0.1", port),
                                             functools.partial(Handler, directory=str(WEB)))
    print(f"RoboCore Wheel-Leg app on http://localhost:{port}", flush=True)
    if lan:
        address = lan_address()
        if address:
            url = f"http://{address}:{port}"
            print(f"On a phone on the same Wi-Fi, open {url}", flush=True)
            try:
                import segno
                segno.make(url, error="m").terminal(compact=True, border=2)
            except Exception:       # no segno, or a terminal that cannot draw the code: the address is enough
                pass
        else:
            print("This computer is not on a network, so a phone cannot reach it.", flush=True)
    server.serve_forever()
