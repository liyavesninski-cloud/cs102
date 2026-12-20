import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "src" / "lab3"))

from recommender import Recommender  # type: ignore  # noqa: E402  # pylint: disable=wrong-import-position


class RecommenderTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.movies = {1: "Мстители: Финал", 2: "Хатико", 3: "Дюна", 4: "Унесенные призраками"}
        self.histories = [[2, 1, 3], [1, 4, 3], [2, 2, 2, 2, 2, 3]]

    def test_example(self) -> None:
        self.assertEqual(Recommender(self.movies, self.histories).recommend([2, 4]), "Дюна")

    def test_no_match(self) -> None:
        self.assertIsNone(Recommender(self.movies, [[1, 3]]).recommend([2, 4]))

    def test_empty_user(self) -> None:
        self.assertIsNone(Recommender(self.movies, self.histories).recommend([]))

    def test_all_watched(self) -> None:
        self.assertIsNone(Recommender(self.movies, [[2, 4]]).recommend([2, 4]))

    def test_weighted(self) -> None:
        histories = [[1, 2, 3], [1, 2, 4], [1, 2, 4], [3, 9]]
        movies = {1: "A", 2: "B", 3: "C", 4: "D", 9: "E"}
        self.assertEqual(Recommender(movies, histories, weighted=True).recommend([1, 2]), "D")

    def test_weight_changes_result(self) -> None:
        movies = {1: "A", 2: "B", 3: "C", 4: "D"}
        histories = [[1, 3], [1, 3], [1, 3], [1, 2, 4], [1, 2, 4]]
        self.assertEqual(Recommender(movies, histories).recommend([1, 2]), "C")
        self.assertEqual(Recommender(movies, histories, weighted=True).recommend([1, 2]), "D")

    def test_from_files(self) -> None:
        self.assertEqual(Recommender.from_files().recommend([2, 4]), "Дюна")
