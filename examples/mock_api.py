"""Local-only demonstration API. Uses fake tokens and synthetic responses."""
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        token = self.headers.get("Authorization", "")
        if self.path == "/api/private/profile":
            status = 200 if token == "Bearer demo-user-token" else 401
        elif self.path == "/api/admin/health":
            status = 403
        else:
            status = 404
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"demo": true}')

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    print("Local demo listening on http://127.0.0.1:8080")
    HTTPServer(("127.0.0.1", 8080), Handler).serve_forever()
