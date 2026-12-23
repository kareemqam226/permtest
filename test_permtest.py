import unittest

import permtest


def series(n, start=100.0, step=1.0):
    return [permtest.Day(f"2026-01-{i+1:02d}", start + i * step) for i in range(n)]


class TestBasics(unittest.TestCase):
    def test_daily_returns(self):
        r = permtest.daily_returns(series(3))
        self.assertEqual(len(r), 2)
        self.assertAlmostEqual(r[0], 0.01, places=4)

    def test_rule_returns_length(self):
        days = series(30)
        r = permtest.rule_returns(permtest.daily_returns(days), [d.close for d in days], 10, False)
        self.assertEqual(len(r), 30 - 2 - 10)   # returns are n-1, and the last day has no next day

    def test_rising_series_makes_long_rule_positive(self):
        days = series(40)
        r = permtest.rule_returns(permtest.daily_returns(days), [d.close for d in days], 10, False)
        self.assertTrue(all(v > 0 for v in r))

    def test_falling_series_makes_long_rule_flat(self):
        days = series(40, start=200.0, step=-1.0)
        r = permtest.rule_returns(permtest.daily_returns(days), [d.close for d in days], 10, False)
        self.assertTrue(all(v == 0 for v in r))

    def test_short_series_returns_nothing(self):
        days = series(5)
        self.assertEqual(permtest.rule_returns(permtest.daily_returns(days), [d.close for d in days], 10, False), [])


class TestGrid(unittest.TestCase):
    def test_grid_size(self):
        days = series(60)
        g = permtest.grid(permtest.daily_returns(days), [d.close for d in days], [5, 10, 20])
        self.assertEqual(len(g), 6)

    def test_permutation_is_deterministic(self):
        days = series(60, step=0.7)
        rets = permtest.daily_returns(days)
        closes = [d.close for d in days]
        a = permtest.permutation_test(rets, closes, [5, 10], iterations=20, seed=7)
        b = permtest.permutation_test(rets, closes, [5, 10], iterations=20, seed=7)
        self.assertEqual(a["p_value"], b["p_value"])

    def test_p_value_is_a_probability(self):
        days = series(60, step=0.3)
        res = permtest.permutation_test(permtest.daily_returns(days), [d.close for d in days],
                                        [5, 10], iterations=20, seed=1)
        self.assertGreaterEqual(res["p_value"], 0.0)
        self.assertLessEqual(res["p_value"], 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
