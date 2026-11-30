#!/usr/bin/env python3
"""Unit tests for the v9 order-block stop + lateness gauge.
Run: ~/workspace/gate-scanner/venv/bin/python -m unittest discover -s ~/workspace/gate-scanner/tests -v
Pure functions only — no network."""
import os
import sys
import unittest

sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
import gate_scan as g


def mk(t, o, h, l, c):
    return {"t": t, "o": o, "h": h, "l": l, "c": c}


def flat(n, base=100.0, body=0.5):
    """n small-body candles drifting flat (no displacement anywhere)."""
    out = []
    for i in range(n):
        out.append(mk(1000 + i * 14400, base, base + 1.0, base - 1.0, base + body))
    return out


def bear_ob_setup():
    """25 flat candles, then an up-candle (the OB, zone 99-103) and a
    displacement down-candle closing below its low. OB stays live."""
    h4 = flat(25, base=100.0, body=0.5)
    h4.append(mk(1000 + 25 * 14400, 100.0, 103.0, 99.0, 102.0))   # OB candle
    h4.append(mk(1000 + 26 * 14400, 102.0, 102.5, 96.0, 97.0))    # displacement
    h4.append(mk(1000 + 27 * 14400, 97.0, 98.0, 96.5, 97.5))      # flat after
    h4.append(mk(1000 + 28 * 14400, 97.5, 98.5, 97.0, 98.0))
    return h4


def bull_ob_setup():
    """25 flat candles, then a down-candle (the OB, zone 97-101) and a
    displacement up-candle closing above its high. OB stays live."""
    h4 = flat(25, base=100.0, body=0.5)
    h4.append(mk(1000 + 25 * 14400, 100.0, 101.0, 97.0, 98.0))    # OB candle
    h4.append(mk(1000 + 26 * 14400, 98.0, 104.0, 97.5, 103.0))    # displacement
    h4.append(mk(1000 + 27 * 14400, 103.0, 103.5, 102.0, 102.5))
    h4.append(mk(1000 + 28 * 14400, 102.5, 103.0, 102.0, 102.8))
    return h4


class TestOrderBlocks(unittest.TestCase):
    def test_bearish_ob_found(self):
        obs = g.order_blocks(bear_ob_setup())
        self.assertIn(("bear", 99.0, 103.0, 1000 + 25 * 14400), obs)

    def test_mitigated_ob_excluded(self):
        h4 = bear_ob_setup()
        # Later close above the zone high kills the bearish OB.
        h4.append(mk(1000 + 29 * 14400, 98.0, 105.0, 97.0, 104.0))
        obs = g.order_blocks(h4)
        self.assertNotIn(("bear", 99.0, 103.0, 1000 + 25 * 14400), obs)

    def test_wick_inside_zone_does_not_kill(self):
        h4 = bear_ob_setup()
        # High pokes above the zone high but the close stays below it.
        h4.append(mk(1000 + 29 * 14400, 98.0, 104.0, 97.0, 102.0))
        obs = g.order_blocks(h4)
        self.assertIn(("bear", 99.0, 103.0, 1000 + 25 * 14400), obs)

    def test_bullish_ob_found(self):
        obs = g.order_blocks(bull_ob_setup())
        self.assertIn(("bull", 97.0, 101.0, 1000 + 25 * 14400), obs)

    def test_no_false_ob_without_displacement(self):
        # Uniform small bodies: no candle reaches 1.2x the median body.
        obs = g.order_blocks(flat(30, base=100.0, body=0.5))
        self.assertEqual(obs, [])

    def test_bullish_ob_mitigated_by_close_below(self):
        h4 = bull_ob_setup()
        h4.append(mk(1000 + 29 * 14400, 102.0, 103.0, 95.0, 96.0))
        obs = g.order_blocks(h4)
        self.assertNotIn(("bull", 97.0, 101.0, 1000 + 25 * 14400), obs)


class TestObStopFor(unittest.TestCase):
    def test_short_nearest_bear_above(self):
        cand, zone = g.ob_stop_for("SHORT", 98.0, 97.0, bear_ob_setup(), 1.0)
        self.assertEqual(zone, [99.0, 103.0])
        self.assertAlmostEqual(cand, 103.1)  # OB high + 0.1*ATR

    def test_short_no_ob_above(self):
        cand, zone = g.ob_stop_for("SHORT", 104.0, 103.0, bear_ob_setup(), 1.0)
        self.assertIsNone(cand)
        self.assertIsNone(zone)

    def test_short_entry_inside_zone_uses_that_zone(self):
        # Entry 101 sits inside the 99-103 bearish zone: the stop must
        # clear THAT block, not the next one up.
        cand, zone = g.ob_stop_for("SHORT", 101.0, 100.0, bear_ob_setup(), 1.0)
        self.assertEqual(zone, [99.0, 103.0])
        self.assertAlmostEqual(cand, 103.1)

    def test_long_entry_inside_zone_uses_that_zone(self):
        cand, zone = g.ob_stop_for("LONG", 99.0, 100.0, bull_ob_setup(), 1.0)
        self.assertEqual(zone, [97.0, 101.0])
        self.assertAlmostEqual(cand, 96.9)

    def test_long_nearest_bull_below(self):
        cand, zone = g.ob_stop_for("LONG", 102.0, 103.0, bull_ob_setup(), 1.0)
        self.assertEqual(zone, [97.0, 101.0])
        self.assertAlmostEqual(cand, 96.9)  # OB low - 0.1*ATR


class TestApplyObStop(unittest.TestCase):
    def test_candidate_passes_ratio_used(self):
        # 13:15-style HYPE: entry 59.33, OB 59.17-60.71, net 2.63.
        sl, used, gap = g.apply_ob_stop("SHORT", 59.33, 58.15, 60.78,
                                        [59.17, 60.71], 2.63, 1.0)
        self.assertAlmostEqual(sl, 60.78)
        self.assertTrue(used)
        self.assertFalse(gap)

    def test_candidate_fails_ratio_wick_kept_flag_set(self):
        # Fresh HYPE at the low: entry 56.72, OB stop 60.78 unaffordable.
        sl, used, gap = g.apply_ob_stop("SHORT", 56.72, 58.01, 60.78,
                                        [59.17, 60.71], 2.72, 1.0)
        self.assertAlmostEqual(sl, 58.01)
        self.assertFalse(used)
        self.assertTrue(gap)

    def test_no_ob_unchanged(self):
        sl, used, gap = g.apply_ob_stop("SHORT", 56.72, 58.01, None, None, 2.72, 1.0)
        self.assertAlmostEqual(sl, 58.01)
        self.assertFalse(used)
        self.assertFalse(gap)

    def test_wick_already_beyond_ob_unchanged_no_flag(self):
        sl, used, gap = g.apply_ob_stop("SHORT", 59.33, 60.85, 60.78,
                                        [59.17, 60.71], 2.63, 1.0)
        self.assertAlmostEqual(sl, 60.85)
        self.assertFalse(used)
        self.assertFalse(gap)

    def test_long_candidate_passes(self):
        sl, used, gap = g.apply_ob_stop("LONG", 100.0, 98.5, 94.9,
                                        [95.0, 97.0], 6.0, 1.0)
        self.assertAlmostEqual(sl, 94.9)
        self.assertTrue(used)
        self.assertFalse(gap)

    def test_long_wick_already_beyond_no_flag(self):
        sl, used, gap = g.apply_ob_stop("LONG", 100.0, 94.0, 94.9,
                                        [95.0, 97.0], 6.0, 1.0)
        self.assertAlmostEqual(sl, 94.0)
        self.assertFalse(used)
        self.assertFalse(gap)


class TestObLateness(unittest.TestCase):
    def test_xrp_fresh_21h00_late(self):
        # Entry 0.895, OB lo 0.9796, net 1.89 -> 9.45% / 1.89 = 5.0x.
        dist, x, late, reason = g.ob_lateness("SHORT", 0.895, [0.9796, 0.9936], 1.89)
        self.assertAlmostEqual(dist, 9.45, places=1)
        self.assertAlmostEqual(x, 5.0, places=1)
        self.assertTrue(late)
        self.assertIn("too late", reason)

    def test_xrp_1315_style_not_late(self):
        # Entry 0.9256, same OB, net 1.93 -> 5.83% / 1.93 = 3.0x.
        dist, x, late, reason = g.ob_lateness("SHORT", 0.9256, [0.9796, 0.9936], 1.93)
        self.assertAlmostEqual(dist, 5.83, places=1)
        self.assertAlmostEqual(x, 3.0, places=1)
        self.assertFalse(late)
        self.assertIsNone(reason)

    def test_hype_fresh_not_late(self):
        # Entry 56.72, OB lo 59.17, net 2.72 -> 4.32% / 2.72 = 1.6x.
        dist, x, late, reason = g.ob_lateness("SHORT", 56.72, [59.17, 60.71], 2.72)
        self.assertAlmostEqual(dist, 4.32, places=1)
        self.assertAlmostEqual(x, 1.6, places=1)
        self.assertFalse(late)

    def test_no_ob_no_lateness(self):
        dist, x, late, reason = g.ob_lateness("SHORT", 56.72, None, 2.72)
        self.assertIsNone(dist)
        self.assertIsNone(x)
        self.assertFalse(late)

    def test_entry_inside_zone_distance_zero(self):
        dist, x, late, reason = g.ob_lateness("SHORT", 59.50, [59.17, 60.71], 2.72)
        self.assertEqual(dist, 0.0)
        self.assertEqual(x, 0.0)
        self.assertFalse(late)

    def test_no_net_move_no_lateness_call(self):
        dist, x, late, reason = g.ob_lateness("SHORT", 0.895, [0.9796, 0.9936], 0.0)
        self.assertAlmostEqual(dist, 9.45, places=1)
        self.assertIsNone(x)
        self.assertFalse(late)


if __name__ == "__main__":
    unittest.main()
