import json
import threading
import unittest
from http.client import HTTPConnection
from http.server import HTTPServer

from leaderboard import PAGE_SIZE, SCORES, Handler, page_of_scores


class LeaderboardTest(unittest.TestCase):
    def test_a_page_is_sorted_and_full(self) -> None:
        page = page_of_scores(2)
        self.assertEqual(len(page), PAGE_SIZE)
        self.assertEqual(page, sorted(page, key=lambda score: score["pp"], reverse=True))

    def test_the_first_page_has_the_best_scores(self) -> None:
        best = sorted(SCORES, key=lambda score: score["pp"], reverse=True)[:PAGE_SIZE]
        self.assertEqual(page_of_scores(1), best)

    def test_the_pages_have_every_score_once(self) -> None:
        pages = [score for page in range(1, 5) for score in page_of_scores(page)]
        self.assertEqual(len(pages), len(SCORES))
        self.assertCountEqual(pages, SCORES)


class QuietHandler(Handler):
    def log_message(self, format: str, *args: object) -> None:
        pass


class ScoresEndpointTest(unittest.TestCase):
    def setUp(self) -> None:
        server = HTTPServer(("127.0.0.1", 0), QuietHandler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.port = server.server_address[1]

    def get(self, path: str) -> tuple[int, object]:
        connection = HTTPConnection("127.0.0.1", self.port, timeout=5)
        self.addCleanup(connection.close)
        connection.request("GET", path)
        response = connection.getresponse()
        return response.status, json.loads(response.read())

    def test_page_1_is_the_default(self) -> None:
        self.assertEqual(self.get("/scores"), (200, page_of_scores(1)))
        self.assertEqual(self.get("/scores?page=1"), (200, page_of_scores(1)))

    def test_a_page_after_the_last_is_empty(self) -> None:
        self.assertEqual(self.get("/scores?page=5"), (200, []))

    def test_a_page_that_isnt_a_whole_number_from_1_is_refused(self) -> None:
        for page in ["abc", "0", "-1", "", "1.5", "%2B1", "%201"]:
            with self.subTest(page=page):
                status, body = self.get(f"/scores?page={page}")
                self.assertEqual(status, 400)
                self.assertEqual(body, {"error": "page must be a whole number from 1"})

    def test_a_page_with_many_digits_is_read_as_its_number(self) -> None:
        self.assertEqual(self.get(f"/scores?page={'9' * 5000}"), (200, []))
        self.assertEqual(self.get(f"/scores?page={'0' * 5000}1"), (200, page_of_scores(1)))


if __name__ == "__main__":
    unittest.main()
