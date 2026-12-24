import json
import time

import cv2

import actions
from controller import HoldTrigger
from gestures import PALM_CENTER, classify
from hand_tracker import HandTracker
from swipe import SwipeDetector

HOLD_GESTURES = {"TWO_FINGERS", "FIST"}


def load_config(path="config.json"):
    with open(path) as f:
        return json.load(f)


class Smoother:
    """Exponential moving average to reduce jitter."""
    def __init__(self, alpha=0.5):
        self.alpha = alpha
        self.value = None

    def __call__(self, x, y):
        if self.value is None:
            self.value = (x, y)
        else:
            px, py = self.value
            self.value = (px + self.alpha * (x - px), py + self.alpha * (y - py))
        return self.value

    def reset(self):
        self.value = None


def draw_hud(frame, gesture, progress, message):
    cv2.putText(frame, f"Gesture: {gesture}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    if progress > 0:
        cv2.rectangle(frame, (10, 45), (210, 65), (255, 255, 255), 2)
        cv2.rectangle(frame, (10, 45), (10 + int(200 * progress), 65), (0, 255, 0), -1)
    if message:
        cv2.putText(frame, message, (10, 110),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 200, 255), 3)


def main():
    cfg = load_config()
    keymap = cfg["keymap"]

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    tracker = HandTracker()
    swipe = SwipeDetector()
    trigger = HoldTrigger(cfg["hold_time"], cfg["cooldown"])
    smooth = Smoother()

    pinch_anchor = None
    message, message_time = "", 0.0

    def fire(event):
        nonlocal message, message_time
        actions.run(event, keymap)
        message, message_time = event, time.time()

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        now = time.time()

        hand = tracker.process(frame)
        gesture, progress = "NONE", 0.0

        if hand:
            pts = hand["points"]
            gesture = classify(pts, cfg["pinch_threshold"])
            cx, cy = smooth(*pts[PALM_CENTER])
            tracker.draw(frame, hand["raw"])

            # Swipes (open palm only)
            if gesture == "OPEN_PALM":
                event = swipe.update(cx, cy, now)
                if event:
                    fire(event)
            else:
                swipe.reset()

            # Volume (pinch + move up/down)
            if gesture == "PINCH":
                if pinch_anchor is None:
                    pinch_anchor = cy
                delta = pinch_anchor - cy  # screen y grows downward
                if abs(delta) > cfg["volume_step"]:
                    fire("VOLUME_UP" if delta > 0 else "VOLUME_DOWN")
                    pinch_anchor = cy
            else:
                pinch_anchor = None

            # Hold gestures (play/pause, mute)
            held = gesture if gesture in HOLD_GESTURES else None
            fired, progress = trigger.update(held, now)
            if fired:
                fire(gesture)
        else:
            swipe.reset()
            smooth.reset()
            pinch_anchor = None
            trigger.update(None, now)

        shown = message if now - message_time < 1.0 else ""
        draw_hud(frame, gesture, progress, shown)
        cv2.imshow("Gesture Controller", frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()