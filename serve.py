#!/usr/bin/env python3
"""Local preview that matches Vercel's clean URLs: /about serves site/about.html."""
import http.server, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def send_head(self):
        path = self.path.split("?")[0].split("#")[0]
        if path != "/" and not os.path.splitext(path)[1] and os.path.isfile(os.path.join(ROOT, path.lstrip("/") + ".html")):
            self.path = path + ".html"
        elif not os.path.exists(os.path.join(ROOT, path.lstrip("/"))) and path != "/":
            self.path = "/404.html"
        return super().send_head()
port = int(sys.argv[1]) if len(sys.argv) > 1 else 4322
http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
