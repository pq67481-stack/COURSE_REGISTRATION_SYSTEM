"""Live preview: track the index tip, move the cursor, show mapped x,y."""

from __future__ import annotations

import sys

import cv2

from . import config
from .hand_tracker import HandTracker, index_tip
from .hud import hud_text
from .mouse_controller import MouseController


def draw_hud(frame, text: str) -> None:
    cv2.rectangle(frame, (8, 8), (420, 44), (0, 0, 0), -1)
    cv2.putText(
        frame,
        text,
        (16, 34),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )


def run() -> int:
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    if not cap.isOpened():
        print("Could not open camera", config.CAMERA_INDEX, file=sys.stderr)
        return 1

    tracker = HandTracker()
    mouse = MouseController()

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if config.MIRROR_PREVIEW:
                frame = cv2.flip(frame, 1)

            landmarks = tracker.process(frame)
            mapped = None
            if landmarks is not None:
                tracker.draw(frame, landmarks)
                tip = index_tip(landmarks)
                if tip is not None:
                    # Always move while the index tip is tracked (pointing
                    # classifier arrives in a later task).
                    mapped = mouse.map_and_move(tip.x, tip.y)
            else:
                mouse.reset_smoothing()

            draw_hud(frame, hud_text(mapped))
            cv2.imshow(config.WINDOW_NAME, frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
    finally:
        tracker.close()
        cap.release()
        cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
