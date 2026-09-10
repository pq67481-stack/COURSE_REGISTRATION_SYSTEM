"""Classify hand poses from MediaPipe landmarks.

GM-04: a thumb–index pinch is ``PINCH`` when the 2D fingertip distance is
strictly less than ``config.PINCH_THRESHOLD`` (normalized image coords).
"""

from __future__ import annotations

from typing import Optional, Sequence

from . import config
from .hand_tracker import INDEX_TIP, Landmark

PINCH = "PINCH"

# MediaPipe Hands — thumb fingertip.
THUMB_TIP = 4


def thumb_index_distance(landmarks: Sequence[Landmark]) -> Optional[float]:
    """Euclidean distance between thumb and index tips in x/y (ignore z)."""
    if landmarks is None or len(landmarks) <= max(THUMB_TIP, INDEX_TIP):
        return None
    thumb = landmarks[THUMB_TIP]
    index = landmarks[INDEX_TIP]
    dx = thumb.x - index.x
    dy = thumb.y - index.y
    return (dx * dx + dy * dy) ** 0.5


def classify(landmarks: Optional[Sequence[Landmark]]) -> Optional[str]:
    """Return ``PINCH`` when thumb–index distance < ``config.PINCH_THRESHOLD``.

    Returns ``None`` when landmarks are missing or the fingers are not pinched.
    Right-click / drag / fist are out of scope.
    """
    dist = thumb_index_distance(landmarks) if landmarks is not None else None
    if dist is not None and dist < config.PINCH_THRESHOLD:
        return PINCH
    return None
