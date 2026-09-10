"""MediaPipe hand landmarks (21 points) for the live preview and index tip."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

# MediaPipe Hands — index fingertip.
INDEX_TIP = 8

# Classic Hands connections (wrist + fingers). Used if the runtime has no
# mp.solutions drawing utils.
_HAND_CONNECTIONS: Tuple[Tuple[int, int], ...] = (
    (0, 1),
    (1, 2),
    (2, 3),
    (3, 4),
    (0, 5),
    (5, 6),
    (6, 7),
    (7, 8),
    (5, 9),
    (9, 10),
    (10, 11),
    (11, 12),
    (9, 13),
    (13, 14),
    (14, 15),
    (15, 16),
    (13, 17),
    (17, 18),
    (18, 19),
    (19, 20),
    (0, 17),
)


@dataclass(frozen=True)
class Landmark:
    x: float
    y: float
    z: float = 0.0


Landmarks = List[Landmark]


class HandTracker:
    """Return 21 landmarks or None. Prefers Tasks API, falls back to solutions."""

    def __init__(self) -> None:
        self._mode = "none"
        self._landmarker = None
        self._solutions_hands = None
        self._timestamp_ms = 0
        self._init_backend()

    def _init_backend(self) -> None:
        try:
            from mediapipe.tasks.python import vision
            from mediapipe.tasks.python.core import base_options as base_opts
            from mediapipe.tasks.python.vision.core.vision_task_running_mode import (
                VisionTaskRunningMode,
            )
            import mediapipe as mp

            model_path = _resolve_hand_model()
            if model_path:
                options = vision.HandLandmarkerOptions(
                    base_options=base_opts.BaseOptions(model_asset_path=model_path),
                    running_mode=VisionTaskRunningMode.VIDEO,
                    num_hands=1,
                )
                self._landmarker = vision.HandLandmarker.create_from_options(options)
                self._mp = mp
                self._mode = "tasks"
                return
        except Exception:
            self._landmarker = None

        try:
            import mediapipe as mp

            self._solutions_hands = mp.solutions.hands.Hands(
                static_image_mode=False,
                max_num_hands=1,
                min_detection_confidence=0.6,
                min_tracking_confidence=0.5,
            )
            self._mp = mp
            self._mode = "solutions"
        except Exception:
            self._mode = "none"

    def process(self, frame_bgr) -> Optional[Landmarks]:
        if frame_bgr is None:
            return None
        if self._mode == "tasks":
            return self._process_tasks(frame_bgr)
        if self._mode == "solutions":
            return self._process_solutions(frame_bgr)
        return None

    def _process_tasks(self, frame_bgr) -> Optional[Landmarks]:
        import mediapipe as mp

        rgb = frame_bgr[:, :, ::-1].copy()
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        self._timestamp_ms += 33
        result = self._landmarker.detect_for_video(mp_image, self._timestamp_ms)
        if not result.hand_landmarks:
            return None
        pts = result.hand_landmarks[0]
        if len(pts) < 21:
            return None
        return [Landmark(p.x, p.y, getattr(p, "z", 0.0)) for p in pts]

    def _process_solutions(self, frame_bgr) -> Optional[Landmarks]:
        rgb = frame_bgr[:, :, ::-1]
        result = self._solutions_hands.process(rgb)
        if not result.multi_hand_landmarks:
            return None
        pts = result.multi_hand_landmarks[0].landmark
        if len(pts) < 21:
            return None
        return [Landmark(p.x, p.y, getattr(p, "z", 0.0)) for p in pts]

    def draw(self, frame_bgr, landmarks: Sequence[Landmark]) -> None:
        import cv2

        h, w = frame_bgr.shape[:2]
        for a, b in _HAND_CONNECTIONS:
            if a >= len(landmarks) or b >= len(landmarks):
                continue
            pa = (int(landmarks[a].x * w), int(landmarks[a].y * h))
            pb = (int(landmarks[b].x * w), int(landmarks[b].y * h))
            cv2.line(frame_bgr, pa, pb, (40, 220, 80), 2, cv2.LINE_AA)
        for i, lm in enumerate(landmarks):
            center = (int(lm.x * w), int(lm.y * h))
            color = (0, 255, 255) if i == INDEX_TIP else (40, 220, 80)
            cv2.circle(frame_bgr, center, 4, color, -1, cv2.LINE_AA)

    def close(self) -> None:
        if self._solutions_hands is not None:
            self._solutions_hands.close()
            self._solutions_hands = None
        self._landmarker = None


def index_tip(landmarks: Sequence[Landmark]) -> Optional[Landmark]:
    if landmarks is None or len(landmarks) <= INDEX_TIP:
        return None
    return landmarks[INDEX_TIP]


def _resolve_hand_model() -> Optional[str]:
    """Optional local Tasks model; solutions backend is used if missing."""
    from pathlib import Path

    here = Path(__file__).resolve().parent / "models" / "hand_landmarker.task"
    return str(here) if here.is_file() else None
