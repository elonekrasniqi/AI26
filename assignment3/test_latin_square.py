import unittest
from latin_square import solve, valid


class LatinSquareTests(unittest.TestCase):
    def test_sizes(self):
        for n in (3, 4, 5):
            with self.subTest(n=n):
                board = [[0] * n for _ in range(n)]
                board[0] = list(range(1, n + 1))
                for r in range(n):
                    board[r][0] = r + 1
                result, stats = solve(board)
                self.assertIsNotNone(result)
                self.assertTrue(valid(result))
                self.assertTrue(all(0 not in row for row in result))
                self.assertGreater(stats['nodes'], 0)

    def test_invalid_board(self):
        with self.assertRaises(ValueError):
            solve([[1, 1], [0, 0]])

    def test_given_values_preserved(self):
        result, _ = solve([[1, 0, 0], [0, 2, 0], [0, 0, 3]])
        self.assertIsNotNone(result)
        self.assertEqual([result[i][i] for i in range(3)], [1, 2, 3])


if __name__ == '__main__':
    unittest.main()
