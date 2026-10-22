import unittest
from eight_puzzle import search_tree as puzzle_tree, START as PUZZLE_START, GOAL
from missionaries_cannibals import search_tree as river_tree, solution_path, valid
from workforce_scheduling import search_tree as workforce_tree


class SearchTreeTests(unittest.TestCase):
    def test_eight_puzzle(self):
        edges, parents = puzzle_tree(max_depth=2)
        self.assertIn(GOAL, parents)
        self.assertTrue(any(src == PUZZLE_START for src, _, _ in edges))

    def test_missionaries(self):
        edges, parents = river_tree()
        path = solution_path(parents)
        self.assertIsNotNone(path)
        self.assertTrue(all(valid(s) for s in path))
        self.assertEqual(len(path)-1, 11)

    def test_workforce(self):
        edges = workforce_tree(3)
        leaves = [dst for _, _, dst in edges if len(dst) == 3]
        self.assertTrue(leaves)
        for schedule in leaves:
            for day in schedule:
                self.assertEqual(len(set(day)), 3)
            for a, b in zip(schedule, schedule[1:]):
                self.assertTrue(all(a[i] != b[i] for i in range(3)))


if __name__ == '__main__':
    unittest.main()
