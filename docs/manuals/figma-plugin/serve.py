"""Tiny local server for the RoboCore Docs Builder Figma dev plugin.
GET /ping, GET /assets/<file> (from ../assets), POST /upload?name=<file> (saved to ./out)."""
import http.server, pathlib, urllib.parse, sys

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


class H(http.server.BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")

    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/ping":
            body = b"pong"
        elif u.path.startswith("/assets/"):
            rel = urllib.parse.unquote(u.path[len("/assets/"):])
            f = (ASSETS / rel).resolve()
            if ASSETS.resolve() not in f.parents or not f.is_file():
                self.send_response(404); self._cors(); self.end_headers(); return
            body = f.read_bytes()
        else:
            self.send_response(404); self._cors(); self.end_headers(); return
        self.send_response(200); self._cors()
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        name = pathlib.Path(urllib.parse.parse_qs(u.query).get("name", ["upload.bin"])[0]).name
        n = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(n)
        (OUT / name).write_bytes(data)
        print(f"saved {name} ({len(data)} bytes)", flush=True)
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(b"ok")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8771
    http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
