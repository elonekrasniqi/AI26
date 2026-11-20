import unittest
from sudoku_solver import PUZZLES, solve, valid_board


class SudokuTests(unittest.TestCase):
    def test_all_levels(self):
        for level, puzzle in PUZZLES.items():
            with self.subTest(level=level):
                solution, _, _ = solve(puzzle)
                self.assertIsNotNone(solution)
                self.assertTrue(valid_board(solution))
                self.assertNotIn(0, solution)
                self.assertTrue(all(ch == '0' or int(ch) == solution[i]
                                    for i, ch in enumerate(puzzle)))

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            solve('1' * 81)

    def test_invalid_length(self):
        with self.assertRaises(ValueError):
            solve('123')


if __name__ == '__main__':
    unittest.main()
