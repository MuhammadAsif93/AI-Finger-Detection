"""Central configuration. Change thresholds here, not in the code."""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "detection.db")
HOST, PORT = "127.0.0.1", 5000

# Camera
FRAME_WIDTH, FRAME_HEIGHT = 640, 480
JPEG_QUALITY = 80
MAX_CAMERA_PROBE = 4

# MediaPipe
MAX_HANDS = 2
DETECTION_CONFIDENCE = 0.6
TRACKING_CONFIDENCE = 0.5
MODEL_COMPLEXITY = 0  # 0 = fastest

# Finger rules
FINGER_EXTEND_RATIO = 1.08   # tip must be this much farther from wrist than PIP
THUMB_ANGLE_DEG = 150        # thumb joint straightness
THUMB_SPREAD_RATIO = 0.5     # thumb tip distance from index base / palm size

# Stabilization
STABLE_WINDOW = 8            # frames in smoothing window
STABLE_RATIO = 0.75          # share of window that must agree
NO_HAND_GRACE_FRAMES = 12    # tolerate short hand loss
DEBOUNCE_SECONDS = 0.3       # min time between stable changes

HISTORY_LIMIT = 50
