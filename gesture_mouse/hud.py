"""Preview overlay helpers (no OpenCV import — safe for unit tests)."""

from __future__ import annotations

from typing import Optional, Tuple


def hud_text(xy: Optional[Tuple[float, float]]) -> str:
    """HUD line with mapped screen integers, or placeholders when no tip."""
    if xy is None:
        return "screen --, --"
    return f"screen {int(xy[0])}, {int(xy[1])}"
