"""Local preview: the Open Seforim site as the root, this reader at /rapoport-toladot/.

    py -3.13 scripts\\serve.py [port]      (default 8791)
"""
import functools
import http.server
import sys
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent.parent
SITE = HERE.parent / "openseforim-site"
SLUG = "rapoport-toladot"


class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        parts = path.split("?", 1)[0].split("#", 1)[0].lstrip("/").split("/", 1)
        if parts[0] == SLUG:
            rest = parts[1] if len(parts) > 1 else ""
            return str(HERE / "docs" / unquote(rest))
        return super().translate_path(path)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8791
    h = functools.partial(Handler, directory=str(SITE))
    print(f"http://localhost:{port}/{SLUG}/", flush=True)
    http.server.ThreadingHTTPServer(("127.0.0.1", port), h).serve_forever()
