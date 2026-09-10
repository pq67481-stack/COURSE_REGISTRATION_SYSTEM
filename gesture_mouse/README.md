# gesture_mouse

Hands-free cursor control from a webcam (MediaPipe Hands + virtual-screen mapping).

## Run

```bash
cd /path/to/repo
python3 -m pip install -r gesture_mouse/requirements.txt
python3 -m gesture_mouse.main
```

Quit with `q`.

Use Python 3.12 if MediaPipe fails to import on newer runtimes.

## GM-03 — cursor mapping

While the index fingertip is tracked, `MouseController.map_and_move` maps it
through `config.ROI_*` onto the **Windows virtual screen** (all monitors) and
applies exponential smoothing (`config.SMOOTHING_ALPHA`). The preview HUD
shows the mapped integer `x, y`.

On one monitor that virtual box is the primary display, so the cursor can
reach every primary edge. On several monitors, normalized 0..1 covers the
full virtual desktop (origin may be negative if a screen sits left/above
the primary).

## GM-04 — pinch left click

`gestures.classify` returns `PINCH` when the thumb–index fingertip distance
is strictly less than `config.PINCH_THRESHOLD`. The **rising edge** of that
pinch calls `MouseController.left_click`, which also respects
`CLICK_COOLDOWN_SEC`. Holding the pinch does not fire extra clicks.

**Verify:** move the cursor onto the taskbar or another app window (not only
this preview), then pinch. That other UI should receive a left click. Right
click and drag are out of scope.
