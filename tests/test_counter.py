import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.finger_counter import count_hand, summarize, gesture_name, Stabilizer
import config

MCP = {"index": 5, "middle": 9, "ring": 13, "little": 17}
MCP_XY = {"index": (0.42, 0.65), "middle": (0.5, 0.62), "ring": (0.58, 0.65), "little": (0.65, 0.7)}


def make_hand(thumb=False, index=False, middle=False, ring=False, little=False, shift=0.0):
    """Synthetic upright hand (wrist at bottom) - 21 landmarks."""
    lm = [(0.5, 0.9, 0)] * 21
    lm = list(lm)
    if thumb:
        lm[1], lm[2], lm[3], lm[4] = (0.45, .85, 0), (0.40, .78, 0), (0.34, .72, 0), (0.24, .62, 0)
    else:
        lm[1], lm[2], lm[3], lm[4] = (0.45, .85, 0), (0.44, .80, 0), (0.46, .74, 0), (0.47, .68, 0)
    for name, up in (("index", index), ("middle", middle), ("ring", ring), ("little", little)):
        x, y = MCP_XY[name]; m = MCP[name]
        lm[m] = (x, y, 0)
        if up:
            lm[m+1], lm[m+2], lm[m+3] = (x, y-.10, 0), (x, y-.17, 0), (x, y-.24, 0)
        else:
            lm[m+1], lm[m+2], lm[m+3] = (x, y-.08, 0), (x, y-.02, 0), (x, y+.04, 0)
    return [(p[0] + shift, p[1], p[2]) for p in lm]


class CounterTests(unittest.TestCase):
    def test_fist(self): self.assertEqual(count_hand(make_hand())["count"], 0)
    def test_one(self): self.assertEqual(count_hand(make_hand(index=True))["count"], 1)
    def test_two(self): self.assertEqual(count_hand(make_hand(index=True, middle=True))["count"], 2)
    def test_three(self): self.assertEqual(count_hand(make_hand(index=True, middle=True, ring=True))["count"], 3)
    def test_four(self): self.assertEqual(count_hand(make_hand(index=True, middle=True, ring=True, little=True))["count"], 4)
    def test_five(self): self.assertEqual(count_hand(make_hand(True, True, True, True, True))["count"], 5)
    def test_thumb_only(self): self.assertEqual(count_hand(make_hand(thumb=True))["count"], 1)

    def test_two_hands(self):
        hands = [{"label": "Left", "confidence": .9, "landmarks": make_hand(True, True, True, True, True)},
                 {"label": "Right", "confidence": .8, "landmarks": make_hand(index=True, middle=True)}]
        (l, r, n), conf = summarize(hands)
        self.assertEqual((l, r, n, l + r), (5, 2, 2, 7)); self.assertAlmostEqual(conf, .85)

    def test_both_open_is_ten(self):
        full = make_hand(True, True, True, True, True)
        (l, r, _), _ = summarize([{"label": "Left", "confidence": 1, "landmarks": full},
                                  {"label": "Right", "confidence": 1, "landmarks": full}])
        self.assertEqual(l + r, 10)

    def test_names(self):
        self.assertEqual(gesture_name(0), "Zero Fingers"); self.assertEqual(gesture_name(1), "One Finger")
        self.assertEqual(gesture_name(10), "Ten Fingers")


class StabilizerTests(unittest.TestCase):
    def setUp(self): config.DEBOUNCE_SECONDS = 0

    def test_needs_stable_frames(self):
        s = Stabilizer()
        self.assertIsNone(s.update((0, 3, 1)))            # single noisy frame ignored
        out = None
        for _ in range(8): out = s.update((0, 3, 1)) or out
        self.assertEqual(s.stable, (0, 3, 1)); self.assertEqual(out, (0, 3, 1))

    def test_short_hand_loss_ignored(self):
        s = Stabilizer()
        for _ in range(8): s.update((0, 3, 1))
        for _ in range(5): s.update(None)
        self.assertEqual(s.stable, (0, 3, 1))

    def test_no_hand_after_grace(self):
        s = Stabilizer()
        for _ in range(8): s.update((0, 3, 1))
        for _ in range(30): s.update(None)
        self.assertEqual(s.stable, (0, 0, 0))


if __name__ == "__main__":
    unittest.main()
