"""Unit tests for pinch classification (GM-04)."""

from __future__ import annotations

import unittest

from gesture_mouse import config
from gesture_mouse.gestures import PINCH, classify, thumb_index_distance
from gesture_mouse.hand_tracker import Landmark


def _hand(thumb_xy, index_xy):
    pts = [Landmark(0.0, 0.0) for _ in range(21)]
    pts[4] = Landmark(thumb_xy[0], thumb_xy[1])
    pts[8] = Landmark(index_xy[0], index_xy[1])
    return pts


class ClassifyPinchTests(unittest.TestCase):
    def test_pinch_when_distance_below_threshold(self):
        # Distance 0.04 < PINCH_THRESHOLD 0.05.
        landmarks = _hand((0.50, 0.50), (0.54, 0.50))
        self.assertLess(thumb_index_distance(landmarks), config.PINCH_THRESHOLD)
        self.assertEqual(classify(landmarks), PINCH)

    def test_not_pinch_when_distance_at_or_above_threshold(self):
        # Exactly at threshold: AC is strictly less-than.
        on_threshold = _hand((0.50, 0.50), (0.50 + config.PINCH_THRESHOLD, 0.50))
        self.assertAlmostEqual(
            thumb_index_distance(on_threshold), config.PINCH_THRESHOLD
        )
        self.assertIsNone(classify(on_threshold))

        far = _hand((0.20, 0.20), (0.80, 0.80))
        self.assertGreater(thumb_index_distance(far), config.PINCH_THRESHOLD)
        self.assertIsNone(classify(far))

    def test_missing_landmarks(self):
        self.assertIsNone(classify(None))
        self.assertIsNone(classify([]))
        self.assertIsNone(classify([Landmark(0.0, 0.0)] * 8))


if __name__ == "__main__":
    unittest.main()
