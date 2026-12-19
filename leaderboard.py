"""Answers GET /scores?page=N with one page of made-up scores, the best first."""

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

PAGE_SIZE = 10
# Pages with more digits than this are all past the last page. It stays well below the digits
# Python's int() accepts, so that limit never decides an answer.
MAX_PAGE_DIGITS = 18
SCORES = [{"player": f"player{number}", "pp": number * 7 % 101} for number in range(1, 35)]


def page_of_scores(page: int) -> list[dict]:
    """Return PAGE, counted from 1, of all scores."""
    ranked = sorted(SCORES, key=lambda score: score["pp"], reverse=True)
    start = (page - 1) * PAGE_SIZE
    return ranked[start : start + PAGE_SIZE]


def parse_page(text: str) -> int:
    """Return the page number in TEXT, or raise ValueError if it isn't a whole number from 1.

    A page with more than MAX_PAGE_DIGITS digits reads as 10**MAX_PAGE_DIGITS, past the last page.
    """
    digits = text.lstrip("0")
    if not (text.isascii() and text.isdigit() and digits):
        raise ValueError("page must be a whole number from 1")
    if len(digits) > MAX_PAGE_DIGITS:
        return 10**MAX_PAGE_DIGITS  # Past the last page, as every longer number is.
    return int(digits)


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
