"""Answers GET /scores?page=N with one page of made-up scores, the best first."""

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

PAGE_SIZE = 10
SCORES = [{"player": f"player{number}", "pp": number * 7 % 101} for number in range(1, 35)]


def page_of_scores(page: int) -> list[dict]:
    """Return PAGE, counted from 1, of all scores."""
    ranked = sorted(SCORES, key=lambda score: score["pp"], reverse=True)
    start = (page - 1) * PAGE_SIZE
    return ranked[start : start + PAGE_SIZE]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        url = urlsplit(self.path)
        if url.path != "/scores":
            self.send_error(404)
            return
        page = int(parse_qs(url.query).get("page", ["1"])[0])
        body = json.dumps(page_of_scores(page)).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
