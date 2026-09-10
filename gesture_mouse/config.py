"""Runtime knobs for gesture_mouse.

ROI_* is a normalized inset of the camera frame. Mapping that inset onto
the full virtual screen lets the cursor reach display edges without the
fingertip sitting on the camera bezel.
"""

# Normalized camera ROI (0–1). Values outside are clamped before mapping.
ROI_X_MIN = 0.15
ROI_X_MAX = 0.85
ROI_Y_MIN = 0.12
ROI_Y_MAX = 0.88

# Exponential smoothing: out = alpha * raw + (1 - alpha) * previous.
# Higher = snappier, lower = steadier.
SMOOTHING_ALPHA = 0.35

# Reserved for later tasks (GM-04 / GM-05). Unused by cursor mapping.
PINCH_THRESHOLD = 0.05
CLICK_COOLDOWN_SEC = 0.35

CAMERA_INDEX = 0
MIRROR_PREVIEW = True
WINDOW_NAME = "gesture_mouse"
