
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

from src.calculator import add


def handle_request(path):
    parsed = urlparse(path)

    if parsed.path == "/health":
        return 200, {"status": "ok"}

    if parsed.path == "/add":
        params = parse_qs(parsed.query)

        try:
            a = float(params["a"][0])
            b = float(params["b"][0])
            result = add(a, b)

            if result.is_integer():
                result = int(result)

            return 200, {"result": result}

        except (KeyError, IndexError, ValueError):
            return 400, {"error": "Invalid or missing numbers"}

    return 404, {"error": "Not found"}


class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, response = handle_request(self.path)

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()

        self.wfile.write(
            json.dumps(response).encode("utf-8")
        )


def run_server():
    server = HTTPServer(("0.0.0.0", 8080), RequestHandler)
    print("HTTP server started on port 8080")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
