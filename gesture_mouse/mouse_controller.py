"""Map a normalized index-fingertip to the OS cursor with smoothing.

Windows uses the virtual screen (SM_*VIRTUALSCREEN): one bounding box
covering every monitor. Origin may be negative when a display sits
left/above the primary. Normalized 0..1 therefore spans all displays,
not only the primary. On a single monitor that box equals the primary
screen, so the cursor can still reach every primary edge (AC #3).
"""

from __future__ import annotations

import sys
import time
from typing import Callable, Optional, Tuple

from . import config

# winuser.h — virtual desktop metrics (all monitors).
_SM_XVIRTUALSCREEN = 76
_SM_YVIRTUALSCREEN = 77
_SM_CXVIRTUALSCREEN = 78
_SM_CYVIRTUALSCREEN = 79

ScreenRect = Tuple[int, int, int, int]  # left, top, width, height
MoveFn = Callable[[int, int], None]
ClickFn = Callable[[], None]
ClockFn = Callable[[], float]


def apply_roi(nx: float, ny: float) -> Tuple[float, float]:
    """Remap a camera-normalized point from the ROI onto 0..1."""
    x_span = config.ROI_X_MAX - config.ROI_X_MIN
    y_span = config.ROI_Y_MAX - config.ROI_Y_MIN
    if x_span <= 0 or y_span <= 0:
        raise ValueError("ROI max must be greater than ROI min")
    u = (nx - config.ROI_X_MIN) / x_span
    v = (ny - config.ROI_Y_MIN) / y_span
    return max(0.0, min(1.0, u)), max(0.0, min(1.0, v))


def virtual_screen_rect() -> ScreenRect:
    """Return (left, top, width, height) of the desktop the cursor may enter."""
    if sys.platform == "win32":
        import ctypes

        user32 = ctypes.windll.user32
        left = int(user32.GetSystemMetrics(_SM_XVIRTUALSCREEN))
        top = int(user32.GetSystemMetrics(_SM_YVIRTUALSCREEN))
        width = int(user32.GetSystemMetrics(_SM_CXVIRTUALSCREEN))
        height = int(user32.GetSystemMetrics(_SM_CYVIRTUALSCREEN))
        if width > 0 and height > 0:
            return left, top, width, height

    try:
        import tkinter as tk

        root = tk.Tk()
        root.withdraw()
        width = int(root.winfo_screenwidth())
        height = int(root.winfo_screenheight())
        root.destroy()
        if width > 0 and height > 0:
            return 0, 0, width, height
    except Exception:
        pass

    return 0, 0, 1920, 1080


def _default_move(x: int, y: int) -> None:
    if sys.platform == "win32":
        import ctypes

        ctypes.windll.user32.SetCursorPos(int(x), int(y))
        return
    try:
        import pyautogui

        pyautogui.FAILSAFE = False
        pyautogui.moveTo(int(x), int(y), duration=0)
    except Exception:
        # Headless CI / no display: mapping still runs; move is a no-op.
        return


def _default_left_click() -> None:
    """OS left click at the current cursor position (any window)."""
    if sys.platform == "win32":
        import ctypes

        # mouse_event: LEFTDOWN then LEFTUP at the current cursor.
        mouse_event = ctypes.windll.user32.mouse_event
        mouse_event(0x0002, 0, 0, 0, 0)  # MOUSEEVENTF_LEFTDOWN
        mouse_event(0x0004, 0, 0, 0, 0)  # MOUSEEVENTF_LEFTUP
        return
    try:
        import pyautogui

        pyautogui.FAILSAFE = False
        pyautogui.click(button="left")
    except Exception:
        # Headless CI / no display: classification still runs; click is a no-op.
        return


class MouseController:
    """ROI map + exponential smoothing + cursor move + pinch left-click."""

    def __init__(
        self,
        screen: Optional[ScreenRect] = None,
        move: Optional[MoveFn] = None,
        alpha: Optional[float] = None,
        click: Optional[ClickFn] = None,
        clock: Optional[ClockFn] = None,
        click_cooldown_sec: Optional[float] = None,
    ) -> None:
        self._screen = screen if screen is not None else virtual_screen_rect()
        self._move = move if move is not None else _default_move
        self._click = click if click is not None else _default_left_click
        self._clock = clock if clock is not None else time.monotonic
        self._alpha = config.SMOOTHING_ALPHA if alpha is None else alpha
        self._click_cooldown_sec = (
            config.CLICK_COOLDOWN_SEC if click_cooldown_sec is None else click_cooldown_sec
        )
        self._smooth_x: Optional[float] = None
        self._smooth_y: Optional[float] = None
        self.last_screen_xy: Optional[Tuple[int, int]] = None
        self._last_click_at: Optional[float] = None
        self._pinching = False

    def reset_smoothing(self) -> None:
        self._smooth_x = None
        self._smooth_y = None

    def map_to_screen(self, nx: float, ny: float) -> Tuple[float, float]:
        """Normalized camera coords → raw (unsmoothed) virtual-screen pixels."""
        u, v = apply_roi(nx, ny)
        left, top, width, height = self._screen
        # Inclusive edges: u/v = 1 lands on the last pixel of the virtual box.
        x = left + u * max(width - 1, 0)
        y = top + v * max(height - 1, 0)
        return x, y

    def map_and_move(self, nx: float, ny: float) -> Tuple[int, int]:
        """Smooth a normalized fingertip and move the OS cursor.

        ``nx``/``ny`` are MediaPipe-style coordinates in 0..1 (after any
        preview mirror). Returns the integer screen position used for the HUD.
        """
        raw_x, raw_y = self.map_to_screen(nx, ny)
        if self._smooth_x is None or self._smooth_y is None:
            self._smooth_x, self._smooth_y = raw_x, raw_y
        else:
            a = self._alpha
            self._smooth_x = a * raw_x + (1.0 - a) * self._smooth_x
            self._smooth_y = a * raw_y + (1.0 - a) * self._smooth_y

        sx = int(round(self._smooth_x))
        sy = int(round(self._smooth_y))
        left, top, width, height = self._screen
        sx = max(left, min(left + max(width - 1, 0), sx))
        sy = max(top, min(top + max(height - 1, 0), sy))
        self.last_screen_xy = (sx, sy)
        self._move(sx, sy)
        return sx, sy

    def left_click(self) -> bool:
        """Fire one OS left click if ``CLICK_COOLDOWN_SEC`` has elapsed.

        Returns True when a click was sent. Holding a pinch must not
        double-fire: callers use :meth:`handle_pinch` (rising edge) and this
        cooldown is a second guard if edges chatter.
        """
        now = self._clock()
        if self._last_click_at is not None:
            if now - self._last_click_at < self._click_cooldown_sec:
                return False
        self._last_click_at = now
        self._click()
        return True

    def handle_pinch(self, is_pinch: bool) -> bool:
        """On a pinch rising edge, call :meth:`left_click`.

        Holding ``is_pinch`` True across frames does not click again.
        Pass False when the hand is lost so the next pinch can edge-trigger.
        """
        rising = bool(is_pinch) and not self._pinching
        self._pinching = bool(is_pinch)
        if rising:
            return self.left_click()
        return False

    def reset_pinch(self) -> None:
        """Clear pinch edge state (hand lost). Does not reset the click clock."""
        self._pinching = False
