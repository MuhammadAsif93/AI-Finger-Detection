"""MediaPipe Hands wrapper: detection, handedness, drawing."""
import cv2
import mediapipe as mp
import config


class HandDetector:
    def __init__(self):
        self._hands_mod = mp.solutions.hands
        self._draw = mp.solutions.drawing_utils
        self._styles = mp.solutions.drawing_styles
        self._hands = self._hands_mod.Hands(
            static_image_mode=False,
            max_num_hands=config.MAX_HANDS,
            model_complexity=config.MODEL_COMPLEXITY,
            min_detection_confidence=config.DETECTION_CONFIDENCE,
            min_tracking_confidence=config.TRACKING_CONFIDENCE,
        )

    def detect(self, frame_bgr):
        """Return list of hands: {label, confidence, landmarks[21], raw}.
        Frame must already be mirrored (selfie view) so labels are correct."""
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        res = self._hands.process(rgb)
        hands = []
        if res.multi_hand_landmarks and res.multi_handedness:
            for lm, hd in zip(res.multi_hand_landmarks, res.multi_handedness):
                c = hd.classification[0]
                hands.append({
                    "label": c.label,
                    "confidence": float(c.score),
                    "landmarks": [(p.x, p.y, p.z) for p in lm.landmark],
                    "raw": lm,
                })
        self._fix_duplicate_labels(hands)
        return hands

    @staticmethod
    def _fix_duplicate_labels(hands):
        """Two hands can never both be 'Left' - assign by screen position."""
        if len(hands) == 2 and hands[0]["label"] == hands[1]["label"]:
            hands.sort(key=lambda h: h["landmarks"][0][0])
            hands[0]["label"], hands[1]["label"] = "Left", "Right"

    def draw(self, frame, hands):
        for h in hands:
            self._draw.draw_landmarks(
                frame, h["raw"], self._hands_mod.HAND_CONNECTIONS,
                self._styles.get_default_hand_landmarks_style(),
                self._styles.get_default_hand_connections_style())

    def close(self):
        self._hands.close()
