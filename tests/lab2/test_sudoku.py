import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "src" / "lab2"))

import sudoku  # type: ignore  # noqa: E402  # pylint: disable=wrong-import-position,import-error


class SudokuTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.grid = [
            list("53..7...."),
            list("6..195..."),
            list(".98....6."),
            list("8...6...3"),
            list("4..8.3..1"),
            list("7...2...6"),
            list(".6....28."),
            list("...419..5"),
            list("....8..79"),
        ]

    def test_group(self) -> None:
        self.assertEqual(sudoku.group([1, 2, 3, 4], 2), [[1, 2], [3, 4]])
        self.assertEqual(sudoku.group([1, 2, 3, 4, 5, 6, 7, 8, 9], 3), [[1, 2, 3], [4, 5, 6], [7, 8, 9]])

    def test_get_row(self) -> None:
        self.assertEqual(sudoku.get_row(self.grid, (0, 0)), list("53..7...."))

    def test_get_col(self) -> None:
        self.assertEqual(sudoku.get_col(self.grid, (0, 0)), ["5", "6", ".", "8", "4", "7", ".", ".", "."])

    def test_get_block(self) -> None:
        self.assertEqual(sudoku.get_block(self.grid, (0, 1)), ["5", "3", ".", "6", ".", ".", ".", "9", "8"])
        self.assertEqual(sudoku.get_block(self.grid, (4, 7)), [".", ".", "3", ".", ".", "1", ".", ".", "6"])

    def test_find_empty_positions(self) -> None:
        self.assertEqual(sudoku.find_empty_positions(self.grid), (0, 2))

    def test_find_possible_values(self) -> None:
        self.assertEqual(sudoku.find_possible_values(self.grid, (0, 2)), {"1", "2", "4"})
        self.assertEqual(sudoku.find_possible_values(self.grid, (4, 7)), {"2", "5", "9"})

    def test_solve_and_check(self) -> None:
        solution = sudoku.solve(self.grid)
        assert solution is not None
        self.assertTrue(sudoku.check_solution(solution))

    def test_check_solution_wrong(self) -> None:
        self.assertFalse(sudoku.check_solution(self.grid))

    def test_generate_sudoku(self) -> None:
        grid = sudoku.generate_sudoku(40)
        empty = sum(1 for row in grid for e in row if e == ".")
        self.assertEqual(empty, 41)
