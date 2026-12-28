"""Serve the 100X Check website. Plain files only: no uploads, no folder listings."""
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HOST = "check.100xprompt.com"


class Site(SimpleHTTPRequestHandler):
    protocol_version, timeout, server_version, sys_version = "HTTP/1.1", 65, "site", ""
    extensions_map = SimpleHTTPRequestHandler.extensions_map | {".webp": "image/webp", ".woff2": "font/woff2", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".html": "text/html; charset=utf-8"}

    def send_head(self):
        if self.headers.get("X-Forwarded-Proto") == "http" and self.headers.get("Host") == HOST:
            self.send_response(301)
            self.send_header("Location", "https://" + HOST + "/" + self.path.lstrip("/"))
            self.send_header("Content-Length", "0")
            return self.end_headers()
        return super().send_head()

    def list_directory(self, path):
        self.send_error(404)

    def end_headers(self):
        still = self.path.split("?")[0].endswith((".webp", ".jpg", ".woff2"))
        self.send_header("Cache-Control", "public, max-age=3600" if still else "no-cache")
        for k, v in (("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "strict-origin-when-cross-origin"), ("X-Frame-Options", "SAMEORIGIN")):
            self.send_header(k, v)
        super().end_headers()

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    root, port = sys.argv[1], int(sys.argv[2])
    ThreadingHTTPServer(("127.0.0.1", port), lambda *a, **k: Site(*a, directory=root, **k)).serve_forever()
