#!/usr/bin/env python3
"""Unit tests for the crash-bounce watch (bounce_watch.py).
Run: ~/workspace/gate-scanner/venv/bin/python -m unittest discover -s ~/workspace/gate-scanner/tests -v
Pure functions only — no network (universe() reads final-76.json only).
"""
import sys
import unittest

sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
import bounce_watch as bw


class TestEvaluate(unittest.TestCase):
    def test_single_crash_no_priors(self):
        # Flat at 100, then one bar down 12% -> first leg.
        closes = [100.0] * 6 + [88.0]
        crash, priors, pct = bw.evaluate(closes)
        self.assertTrue(crash)
        self.assertEqual(priors, 0)
        self.assertAlmostEqual(pct, 12.0)

    def test_two_crashes_is_later_leg(self):
        # Crash at bar -4 (100 -> 88), flat, then another crash (88 -> 77).
        # The first crash sits 4 bars back, inside the 16h prior window.
        closes = [100.0, 100.0, 88.0, 88.0, 88.0, 88.0, 77.0]
        crash, priors, pct = bw.evaluate(closes)
        self.assertTrue(crash)
        self.assertEqual(priors, 1)
        self.assertAlmostEqual(pct, 12.5)

    def test_no_crash(self):
        closes = [100.0, 101.0, 100.5, 102.0, 101.0, 100.0, 99.0]
        crash, priors, pct = bw.evaluate(closes)
        self.assertFalse(crash)
        self.assertEqual(priors, 0)
        self.assertEqual(pct, 0.0)

    def test_old_crash_outside_window(self):
        # Crash 5 bars ago (20h) is outside the 16h prior window.
        closes = [100.0, 88.0, 88.0, 88.0, 88.0, 88.0, 88.0, 88.0, 77.0]
        crash, priors, pct = bw.evaluate(closes)
        self.assertTrue(crash)
        self.assertEqual(priors, 0)

    def test_nine_percent_is_not_a_crash(self):
        closes = [100.0] * 6 + [91.0]
        crash, priors, pct = bw.evaluate(closes)
        self.assertFalse(crash)

    def test_exactly_ten_percent_is_a_crash(self):
        closes = [100.0] * 6 + [90.0]
        crash, priors, pct = bw.evaluate(closes)
        self.assertTrue(crash)
        self.assertAlmostEqual(pct, 10.0)


class TestUniverse(unittest.TestCase):
    def test_exactly_100(self):
        coins = bw.universe()
        self.assertEqual(len(coins), 100)
        self.assertEqual(len(set(coins)), 100)

    def test_includes_known_members(self):
        coins = set(bw.universe())
        for c in ("BTC", "ETH", "HYPE", "ASTER", "WLFI", "PEPE", "UNI"):
            self.assertIn(c, coins)

    def test_excludes_non_members(self):
        # Coins with data dirs from intermediate download work, NOT in the 100.
        coins = set(bw.universe())
        for c in ("NEXO", "XEC", "ZEN", "APT", "CFX", "GALA", "WIF"):
            self.assertNotIn(c, coins)


if __name__ == "__main__":
    unittest.main()
