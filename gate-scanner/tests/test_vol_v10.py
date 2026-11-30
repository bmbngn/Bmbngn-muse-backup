#!/usr/bin/env python3
"""Unit tests for the v10 adaptive vol-scaled stop (vol_ratio, vol_factor).
Run: ~/workspace/gate-scanner/venv/bin/python -m unittest discover -s ~/workspace/gate-scanner/tests -v
Pure functions only — no network."""
import os
import sys
import unittest

sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
import gate_scan as g


def closes_with_vol(n_hours, base_move, last24_move=None, start=100.0):
    """n_hours+1 closes: steady |move| = base_move, except the last 24
    hours use last24_move when given. Moves alternate up/down so the
    price stays near `start` (magnitude only, no trend); every |return|
    equals the move exactly."""
    closes = [start]
    for i in range(n_hours):
        m = last24_move if (last24_move is not None and i >= n_hours - 24) else base_move
        closes.append(closes[-1] * (1 + m if i % 2 == 0 else 1 - m))
    return closes


class TestVolRatio(unittest.TestCase):
    def test_quiet_regime_is_1(self):
        # 744h of steady 0.1% moves: recent mean == baseline median.
        self.assertAlmostEqual(g.vol_ratio(closes_with_vol(744, 0.001)), 1.0, places=2)

    def test_hot_recent_triples(self):
        # Base 0.1%, last 24h at 0.3% -> ratio 3.0.
        self.assertAlmostEqual(
            g.vol_ratio(closes_with_vol(744, 0.001, 0.003)), 3.0, places=2)

    def test_hot_recent_double(self):
        self.assertAlmostEqual(
            g.vol_ratio(closes_with_vol(744, 0.002, 0.004)), 2.0, places=2)

    def test_too_few_closes_is_1(self):
        self.assertEqual(g.vol_ratio(closes_with_vol(10, 0.001)), 1.0)
        self.assertEqual(g.vol_ratio([]), 1.0)
        self.assertEqual(g.vol_ratio([100.0]), 1.0)

    def test_flat_prices_is_1(self):
        self.assertEqual(g.vol_ratio([100.0] * 800), 1.0)

    def test_zero_prices_is_1(self):
        self.assertEqual(g.vol_ratio([0.0] * 800), 1.0)

    def test_single_spike_in_last_24h(self):
        # 23 normal hours + one 2% hour: recent mean (23*0.001+0.02)/24.
        closes = closes_with_vol(744, 0.001)
        closes[-1] = closes[-2] * 1.02
        self.assertAlmostEqual(g.vol_ratio(closes), 1.79, places=2)

    def test_old_hot_patch_does_not_count(self):
        # A hot patch in the middle (hours 100-124) must not lift the
        # ratio: only the last 24h are "recent".
        closes = closes_with_vol(744, 0.001)
        for i in range(100, 124):
            closes[i + 1] = closes[i] * (1 + 0.005 if i % 2 == 0 else 1 - 0.005)
        self.assertAlmostEqual(g.vol_ratio(closes), 1.0, places=2)

    def test_baseline_is_median_not_mean(self):
        # A few huge moves inside the 720h baseline must not inflate the
        # median: baseline stays 0.1% even with 10x 5% moves in history.
        closes = closes_with_vol(744, 0.001)
        for i in (50, 150, 250, 350, 450, 550, 650):
            closes[i + 1] = closes[i] * 1.05
        self.assertAlmostEqual(g.vol_ratio(closes), 1.0, places=2)


class TestVolFactor(unittest.TestCase):
    def test_floor_never_narrows(self):
        self.assertEqual(g.vol_factor(0.5), 1.0)
        self.assertEqual(g.vol_factor(0.5, 0.8), 1.0)
        self.assertEqual(g.vol_factor(1.0), 1.0)

    def test_cap(self):
        self.assertEqual(g.vol_factor(4.0), 2.5)
        self.assertEqual(g.vol_factor(1.0, 5.0), 2.5)
        self.assertEqual(g.vol_factor(2.5), 2.5)

    def test_takes_max_of_own_and_market(self):
        self.assertEqual(g.vol_factor(1.2, 2.0), 2.0)
        self.assertEqual(g.vol_factor(2.0, 1.2), 2.0)
        self.assertEqual(g.vol_factor(1.7, None), 1.7)

    def test_quiet_market_loud_coin(self):
        # Coin hot (2.2x), market quiet (0.9x): the coin's own ratio rules.
        self.assertEqual(g.vol_factor(2.2, 0.9), 2.2)

    def test_quiet_coin_loud_market(self):
        # Coin quiet (0.9x), market hot (1.8x): spillover widens the stop.
        self.assertEqual(g.vol_factor(0.9, 1.8), 1.8)


class TestSlApplication(unittest.TestCase):
    def test_scaled_distance(self):
        # The exact arithmetic scan_contract applies: v3 distance x factor.
        self.assertAlmostEqual(1.0 * g.vol_factor(2.0, None), 2.0)
        self.assertAlmostEqual(1.0 * g.vol_factor(0.7, None), 1.0)
        self.assertAlmostEqual(0.97 * g.vol_factor(2.5, None), 2.425)
        # A 2.5% stop is ~76% survival (test 4); the cap keeps leverage
        # at floor(15/2.5) = 6x instead of collapsing to 3x.
        self.assertEqual(int(15 // 2.5), 6)


if __name__ == "__main__":
    unittest.main()
