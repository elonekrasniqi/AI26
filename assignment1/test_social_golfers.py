import unittest
from social_golfers import solve, validate


class SocialGolfersTests(unittest.TestCase):
    def test_small_instance(self):
        schedule, _ = solve(g=3, p=2, w=3)
        self.assertIsNotNone(schedule)
        self.assertTrue(validate(schedule, 3, 2))

    def test_32_players_two_weeks(self):
        schedule, _ = solve(g=8, p=4, w=2)
        self.assertIsNotNone(schedule)
        self.assertTrue(validate(schedule, 8, 4))

    def test_impossible_counting_bound(self):
        schedule, _ = solve(g=2, p=3, w=3)
        self.assertIsNone(schedule)

    def test_invalid_repeated_pair(self):
        self.assertFalse(validate([[(0, 1), (2, 3)], [(0, 1), (2, 3)]], 2, 2))



class ExtendedTests(unittest.TestCase):
    def test_three_to_five_weeks(self):
        for weeks in (3, 4, 5):
            with self.subTest(weeks=weeks):
                stats = {}
                schedule, nodes = solve(8, 4, weeks, stats=stats)
                self.assertIsNotNone(schedule)
                self.assertTrue(validate(schedule, 8, 4))
                self.assertEqual(nodes, stats['nodes'])
                self.assertGreaterEqual(stats['backtracks'], 0)

    def test_seeded_search_and_forward_check(self):
        for forward_check in (True, False):
            schedule, _ = solve(8, 4, 3, seed=42, forward_check=forward_check)
            self.assertIsNotNone(schedule)
            self.assertTrue(validate(schedule, 8, 4))

    def test_node_limit_is_not_impossibility(self):
        with self.assertRaisesRegex(RuntimeError, 'NODE_LIMIT'):
            solve(8, 4, 2, max_nodes=1)

if __name__ == "__main__":
    unittest.main()
