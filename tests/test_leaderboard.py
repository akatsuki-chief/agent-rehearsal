import unittest

from leaderboard import PAGE_SIZE, page_of_scores


class LeaderboardTest(unittest.TestCase):
    def test_a_page_is_sorted_and_full(self) -> None:
        page = page_of_scores(2)
        self.assertEqual(len(page), PAGE_SIZE)
        self.assertEqual(page, sorted(page, key=lambda score: score["pp"], reverse=True))


if __name__ == "__main__":
    unittest.main()
