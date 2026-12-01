"""Rotation-independent finger counting and result stabilization."""
import math
import time
from collections import Counter, deque
import config

NAMES = ["Zero", "One", "Two", "Three", "Four", "Five",
         "Six", "Seven", "Eight", "Nine", "Ten"]
# (MCP, PIP, TIP) landmark ids
FINGERS = {"index": (5, 6, 8), "middle": (9, 10, 12),
           "ring": (13, 14, 16), "little": (17, 18, 20)}


def gesture_name(n):
    return f"{NAMES[n]} Finger" if n == 1 else f"{NAMES[n]} Fingers"


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _angle(a, b, c):
    """Angle at b (degrees) between points a-b-c."""
    v1, v2 = (a[0] - b[0], a[1] - b[1]), (c[0] - b[0], c[1] - b[1])
    n = math.hypot(*v1) * math.hypot(*v2)
    if n == 0:
        return 0.0
    return math.degrees(math.acos(max(-1.0, min(1.0, (v1[0]*v2[0] + v1[1]*v2[1]) / n))))


def thumb_extended(lm):
    """Thumb: joint must be straight AND tip must be away from the palm."""
    palm = _dist(lm[0], lm[9]) or 1e-6
    straight = _angle(lm[2], lm[3], lm[4]) > config.THUMB_ANGLE_DEG
    spread = _dist(lm[4], lm[5]) > config.THUMB_SPREAD_RATIO * palm
    return straight and spread


def finger_extended(lm, mcp, pip, tip):
    """Finger is up if its tip is farther from the wrist than its PIP joint.
    Distance-from-wrist works for any hand rotation (not just upright)."""
    w = lm[0]
    d_tip = _dist(lm[tip], w)
    return d_tip > _dist(lm[pip], w) * config.FINGER_EXTEND_RATIO and d_tip > _dist(lm[mcp], w)


def count_hand(lm):
    """lm: 21 (x, y, z) landmarks. Returns {finger: bool, 'count': int}."""
    state = {"thumb": thumb_extended(lm)}
    for name, (m, p, t) in FINGERS.items():
        state[name] = finger_extended(lm, m, p, t)
    state["count"] = sum(1 for v in state.values() if v is True)
    return state


def summarize(hands):
    """hands -> ((left, right, n_hands), mean_confidence). One count per label."""
    left = right = 0
    for h in hands:
        c = count_hand(h["landmarks"])["count"]
        if h["label"] == "Left":
            left = c
        else:
            right = c
    conf = sum(h["confidence"] for h in hands) / len(hands)
    return (left, right, len(hands)), conf


class Stabilizer:
    """Majority vote over a frame window + debounce + hand-loss grace period."""
    NO_HAND = (0, 0, 0)

    def __init__(self):
        self.buf = deque(maxlen=config.STABLE_WINDOW)
        self.stable = self.NO_HAND
        self.missing = 0
        self._last_change = 0.0

    def update(self, raw):
        """raw: (left, right, n) or None. Returns new stable tuple on change."""
        if raw is None:
            self.missing += 1
            if self.missing < config.NO_HAND_GRACE_FRAMES:
                return None          # temporary loss: keep last value
            raw = self.NO_HAND
        else:
            self.missing = 0
        self.buf.append(raw)
        if len(self.buf) < config.STABLE_WINDOW // 2:
            return None
        cand, cnt = Counter(self.buf).most_common(1)[0]
        now = time.time()
        if (cnt / len(self.buf) >= config.STABLE_RATIO and cand != self.stable
                and now - self._last_change >= config.DEBOUNCE_SECONDS):
            self.stable, self._last_change = cand, now
            return cand
        return None
