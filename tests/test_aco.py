import itertools
import unittest
from src.aco import Parameters, length, solve


class AcoTests(unittest.TestCase):
    # Test amaçlı sentetik yönlü matris; İstanbul verisi değildir.
    matrix = [[0, 1, 12, 9], [8, 0, 1, 11], [6, 7, 0, 1], [1, 4, 5, 0]]

    def test_closed_directed_optimum_and_history(self):
        result = solve(self.matrix, Parameters(ants=15, iterations=30))
        exact = min(length([0, *perm, 0], self.matrix)
                    for perm in itertools.permutations([1, 2, 3]))
        self.assertEqual(result['distance_km'], exact)
        self.assertEqual(result['route'][0], result['route'][-1])
        self.assertEqual(set(result['route'][:-1]), set(range(4)))
        history = [x['best_km'] for x in result['history']]
        self.assertEqual(history, sorted(history, reverse=True))

    def test_open_route_and_seed(self):
        args = (self.matrix, Parameters(ants=10, iterations=20, seed=6))
        first = solve(*args, start=2, closed=False)
        self.assertEqual(first, solve(*args, start=2, closed=False))
        self.assertEqual(first['route'][0], 2)
        self.assertEqual(len(first['route']), 4)
        self.assertEqual(len(set(first['route'])), 4)
        self.assertEqual(length(first['route'], self.matrix), first['distance_km'])

    def test_invalid_inputs(self):
        for matrix in ([[0]], [[0, 2], [1]], [[0, float('inf')], [1, 0]], [[0, -1], [2, 0]]):
            with self.assertRaises(ValueError):
                solve(matrix)
        with self.assertRaises(ValueError):
            solve(self.matrix, Parameters(evaporation=1))

    def test_asymmetry_is_preserved(self):
        self.assertNotEqual(length([0, 1, 2, 3, 0], self.matrix),
                            length([0, 3, 2, 1, 0], self.matrix))

    def test_zero_cost_edges_and_zero_total(self):
        for matrix in ([[0, 0, 2], [0, 0, 1], [2, 1, 0]], [[0, 0], [0, 0]]):
            result = solve(matrix, Parameters(ants=3, iterations=4))
            self.assertEqual(result['distance_km'], length(result['route'], matrix))
            self.assertEqual(len(result['route']), len(matrix) + 1)


if __name__ == '__main__':
    unittest.main()
