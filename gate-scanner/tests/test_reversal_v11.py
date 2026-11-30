#!/usr/bin/env python3
"""Unit tests for the v11 signal-E redefinition (volume climax, no hammer
shape) in reversal_signals(). Run:
~/workspace/gate-scanner/venv/bin/python -m unittest discover -s ~/workspace/gate-scanner/tests -v
Pure functions only — no network. Closes are flat so B/C/D are False and
funding is empty so A is False; the score is 1 iff E fires, 0 otherwise.
"""
import sys
import unittest

sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
import gate_scan as g


def bars(n, vols, close=100.0):
    """n 4h bars, flat closes, given volumes."""
    out = []
    for i, v in enumerate(vols):
        out.append({"t": str(1000 + i), "o": str(close), "h": str(close),
                    "l": str(close), "c": str(close), "v": str(v)})
    return out


class TestSignalE(unittest.TestCase):
    def test_top1_fires(self):
        # 250 bars, vol 100 throughout, one bar in the last 18 with vol 10000.
        vols = [100] * 250
        vols[240] = 10000
        r = g.reversal_signals(bars(250, vols), [], None, -1)
        self.assertTrue(r["signals"]["volume_climax"])
        self.assertEqual(r["score"], 1)

    def test_ordinary_volume_does_not_fire(self):
        vols = [100] * 250
        r = g.reversal_signals(bars(250, vols), [], None, -1)
        self.assertFalse(r["signals"]["volume_climax"])
        self.assertEqual(r["score"], 0)

    def test_hammer_shape_alone_does_not_fire(self):
        # The old E fired on a hammer-shaped max-volume bar. The new E
        # must not: shape without exceptional volume is not a climax.
        # One bar in the last 18 is a hammer (long lower wick, close in
        # top half) with vol 150 — but five bars earlier in the history
        # have vol 200, so the hammer bar ranks 6th, not top 3.
        vols = [100] * 250
        for i in range(5):
            vols[i] = 200
        h4 = bars(250, vols)
        h4[240] = {"t": "1240", "o": "100", "h": "101", "l": "95",
                   "c": "100.5", "v": "150"}
        r = g.reversal_signals(h4, [], None, -1)
        self.assertFalse(r["signals"]["volume_climax"])
        self.assertEqual(r["score"], 0)

    def test_direction_independent(self):
        # The volume rule has no direction; SHORT and LONG agree.
        vols = [100] * 250
        vols[240] = 10000
        h4 = bars(250, vols)
        self.assertTrue(g.reversal_signals(h4, [], None, -1)["signals"]["volume_climax"])
        self.assertTrue(g.reversal_signals(h4, [], None, 1)["signals"]["volume_climax"])

    def test_short_history_does_not_fire(self):
        # Fewer than 50 bars: not enough history for a percentile.
        vols = [100] * 40
        vols[35] = 10000
        r = g.reversal_signals(bars(40, vols), [], None, -1)
        self.assertFalse(r["signals"]["volume_climax"])


if __name__ == "__main__":
    unittest.main()
