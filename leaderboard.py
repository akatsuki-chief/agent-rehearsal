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


def parse_page(text: str) -> int:
    """Return the page number in TEXT, or raise ValueError saying why it isn't one."""
    if not (text.isascii() and text.isdigit()):
        raise ValueError("page must be a whole number from 1")
    try:
        page = int(text)
    except ValueError:  # Python refuses to convert numbers with more than 4300 digits.
        raise ValueError("page is too large") from None
    if page < 1:
        raise ValueError("page must be a whole number from 1")
    return page


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        url = urlsplit(self.path)
        if url.path != "/scores":
            self.send_error(404)
            return
        try:
            page = parse_page(parse_qs(url.query, keep_blank_values=True).get("page", ["1"])[0])
        except ValueError as error:
            self.send_json(400, {"error": str(error)})
            return
        self.send_json(200, page_of_scores(page))

    def send_json(self, status: int, content: object) -> None:
        body = json.dumps(content).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
