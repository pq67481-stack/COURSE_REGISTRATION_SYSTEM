"""Unit tests for ROI mapping, smoothing, edge reach, and HUD text."""

from __future__ import annotations

import unittest

from gesture_mouse import config
from gesture_mouse.hud import hud_text
from gesture_mouse.mouse_controller import MouseController, apply_roi


class ApplyRoiTests(unittest.TestCase):
    def test_roi_corners_map_to_unit_square(self):
        u0, v0 = apply_roi(config.ROI_X_MIN, config.ROI_Y_MIN)
        u1, v1 = apply_roi(config.ROI_X_MAX, config.ROI_Y_MAX)
        self.assertAlmostEqual(u0, 0.0)
        self.assertAlmostEqual(v0, 0.0)
        self.assertAlmostEqual(u1, 1.0)
        self.assertAlmostEqual(v1, 1.0)

    def test_outside_roi_clamps(self):
        u, v = apply_roi(0.0, 1.0)
        self.assertEqual(u, 0.0)
        self.assertEqual(v, 1.0)


class MapAndMoveTests(unittest.TestCase):
    def setUp(self):
        self.moved = []
        self.screen = (0, 0, 1920, 1080)
        self.mouse = MouseController(
            screen=self.screen,
            move=lambda x, y: self.moved.append((x, y)),
            alpha=config.SMOOTHING_ALPHA,
        )

    def test_primary_edges_reachable(self):
        sx, sy = self.mouse.map_and_move(config.ROI_X_MIN, config.ROI_Y_MIN)
        self.assertEqual((sx, sy), (0, 0))
        self.mouse.reset_smoothing()
        sx, sy = self.mouse.map_and_move(config.ROI_X_MAX, config.ROI_Y_MAX)
        self.assertEqual((sx, sy), (1919, 1079))

    def test_virtual_origin_can_be_negative(self):
        """Multi-monitor: virtual origin left of primary is still addressable."""
        mouse = MouseController(
            screen=(-1920, 0, 3840, 1080),
            move=lambda x, y: None,
            alpha=1.0,
        )
        sx, sy = mouse.map_and_move(config.ROI_X_MIN, config.ROI_Y_MIN)
        self.assertEqual((sx, sy), (-1920, 0))
        mouse.reset_smoothing()
        sx, sy = mouse.map_and_move(config.ROI_X_MAX, config.ROI_Y_MAX)
        self.assertEqual((sx, sy), (1919, 1079))

    def test_smoothing_uses_config_alpha(self):
        self.assertEqual(self.mouse._alpha, config.SMOOTHING_ALPHA)
        first = self.mouse.map_and_move(config.ROI_X_MIN, config.ROI_Y_MIN)
        self.assertEqual(first, (0, 0))
        # Midpoint of ROI → raw (959.5, 539.5); blend toward previous (0, 0).
        mid_x = (config.ROI_X_MIN + config.ROI_X_MAX) / 2.0
        mid_y = (config.ROI_Y_MIN + config.ROI_Y_MAX) / 2.0
        raw_x, raw_y = self.mouse.map_to_screen(mid_x, mid_y)
        a = config.SMOOTHING_ALPHA
        expected_x = int(round(a * raw_x + (1.0 - a) * 0.0))
        expected_y = int(round(a * raw_y + (1.0 - a) * 0.0))
        sx, sy = self.mouse.map_and_move(mid_x, mid_y)
        self.assertEqual((sx, sy), (expected_x, expected_y))
        self.assertEqual(self.moved[-1], (sx, sy))

    def test_hud_shows_integer_xy(self):
        self.assertEqual(hud_text(None), "screen --, --")
        self.assertEqual(hud_text((1024.7, 3.2)), "screen 1024, 3")
        self.assertEqual(hud_text((-100, 20)), "screen -100, 20")
        self.assertEqual(hud_text((10, 20), "PINCH"), "screen 10, 20  PINCH")


class FakeClock:
    def __init__(self, t: float = 0.0):
        self.t = t

    def __call__(self) -> float:
        return self.t


class LeftClickTests(unittest.TestCase):
    def setUp(self):
        self.clicks = []
        self.clock = FakeClock()
        self.mouse = MouseController(
            screen=(0, 0, 1920, 1080),
            move=lambda x, y: None,
            click=lambda: self.clicks.append(self.clock.t),
            clock=self.clock,
            click_cooldown_sec=config.CLICK_COOLDOWN_SEC,
        )

    def test_left_click_respects_cooldown(self):
        self.assertTrue(self.mouse.left_click())
        self.assertEqual(self.clicks, [0.0])
        self.clock.t = config.CLICK_COOLDOWN_SEC - 0.01
        self.assertFalse(self.mouse.left_click())
        self.assertEqual(self.clicks, [0.0])
        self.clock.t = config.CLICK_COOLDOWN_SEC
        self.assertTrue(self.mouse.left_click())
        self.assertEqual(self.clicks, [0.0, config.CLICK_COOLDOWN_SEC])

    def test_holding_pinch_does_not_double_fire(self):
        self.assertTrue(self.mouse.handle_pinch(True))
        self.assertEqual(len(self.clicks), 1)
        self.clock.t = 10.0  # cooldown long expired; still holding
        self.assertFalse(self.mouse.handle_pinch(True))
        self.assertFalse(self.mouse.handle_pinch(True))
        self.assertEqual(len(self.clicks), 1)

    def test_pinch_edge_clicks_again_after_release(self):
        self.assertTrue(self.mouse.handle_pinch(True))
        self.mouse.handle_pinch(False)
        self.clock.t = config.CLICK_COOLDOWN_SEC
        self.assertTrue(self.mouse.handle_pinch(True))
        self.assertEqual(len(self.clicks), 2)

    def test_reset_pinch_allows_next_edge(self):
        self.assertTrue(self.mouse.handle_pinch(True))
        self.mouse.reset_pinch()
        self.clock.t = config.CLICK_COOLDOWN_SEC
        self.assertTrue(self.mouse.handle_pinch(True))
        self.assertEqual(len(self.clicks), 2)


if __name__ == "__main__":
    unittest.main()
