"""Preview overlay helpers (no OpenCV import — safe for unit tests)."""

from __future__ import annotations

from typing import Optional, Tuple


def hud_text(
    xy: Optional[Tuple[float, float]],
    gesture: Optional[str] = None,
) -> str:
    """HUD line with mapped screen integers, or placeholders when no tip."""
    if xy is None:
        base = "screen --, --"
    else:
        base = f"screen {int(xy[0])}, {int(xy[1])}"
    if gesture:
        return f"{base}  {gesture}"
    return base
