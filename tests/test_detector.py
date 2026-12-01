import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from backend.hand_detector import HandDetector


class DetectorTests(unittest.TestCase):
    def test_blank_frame_has_no_hands(self):
        d = HandDetector()
        self.assertEqual(d.detect(np.zeros((480, 640, 3), dtype=np.uint8)), [])
        d.close()

    def test_duplicate_label_fix(self):
        hands = [{"label": "Left", "landmarks": [(0.8, 0, 0)]}, {"label": "Left", "landmarks": [(0.2, 0, 0)]}]
        HandDetector._fix_duplicate_labels(hands)
        self.assertEqual([h["label"] for h in hands], ["Left", "Right"])
        self.assertLess(hands[0]["landmarks"][0][0], hands[1]["landmarks"][0][0])


if __name__ == "__main__":
    unittest.main()
