import http.server
import socketserver
import os

PORT = 8080

class SPARequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        # Translate path to local filesystem path
        path = self.translate_path(self.path)
        # Check if the requested file exists, otherwise serve index.html
        if not os.path.exists(path) or os.path.isdir(path):
            if not os.path.exists(os.path.join(path, "index.html")):
                self.path = "/index.html"
        return super().do_GET()

with socketserver.TCPServer(("0.0.0.0", PORT), SPARequestHandler) as httpd:
    print(f"Serving SPA on http://0.0.0.0:{PORT}")
    httpd.serve_forever()
