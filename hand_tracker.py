import time

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

MODEL_PATH = "hand_landmarker.task"

# Pairs of landmark indices that form the hand skeleton
CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),          # thumb
    (0, 5), (5, 6), (6, 7), (7, 8),          # index
    (5, 9), (9, 10), (10, 11), (11, 12),     # middle
    (9, 13), (13, 14), (14, 15), (15, 16),   # ring
    (13, 17), (17, 18), (18, 19), (19, 20),  # pinky
    (0, 17),                                 # palm edge
]


class HandTracker:
    def __init__(self, max_hands=1, detection_conf=0.7, tracking_conf=0.6):
        options = vision.HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=max_hands,
            min_hand_detection_confidence=detection_conf,
            min_tracking_confidence=tracking_conf,
        )
        self.landmarker = vision.HandLandmarker.create_from_options(options)
        self.last_ts = 0

    def process(self, frame_bgr):
        """Returns {'points': [(x, y) x21], 'raw': [(x, y) x21]} or None."""
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        # VIDEO mode needs strictly increasing timestamps in milliseconds
        ts = int(time.time() * 1000)
        if ts <= self.last_ts:
            ts = self.last_ts + 1
        self.last_ts = ts

        result = self.landmarker.detect_for_video(image, ts)
        if not result.hand_landmarks:
            return None
        points = [(p.x, p.y) for p in result.hand_landmarks[0]]
        return {"points": points, "raw": points}

    def draw(self, frame, raw):
        h, w = frame.shape[:2]
        pix = [(int(x * w), int(y * h)) for x, y in raw]
        for a, b in CONNECTIONS:
            cv2.line(frame, pix[a], pix[b], (0, 255, 0), 2)
        for p in pix:
            cv2.circle(frame, p, 4, (0, 0, 255), -1)