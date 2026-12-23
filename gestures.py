import math

WRIST = 0
THUMB_IP, THUMB_TIP = 3, 4
PALM_CENTER = 9          # middle finger base
PINKY_MCP = 17
FINGERS = [(8, 6), (12, 10), (16, 14), (20, 18)]  # (tip, pip): index..pinky


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def fingers_up(pts):
    """[thumb, index, middle, ring, pinky] -> True if extended."""
    thumb = dist(pts[THUMB_TIP], pts[PINKY_MCP]) > dist(pts[THUMB_IP], pts[PINKY_MCP])
    others = [dist(pts[WRIST], pts[tip]) > dist(pts[WRIST], pts[pip]) for tip, pip in FINGERS]
    return [thumb] + others


def pinch_ratio(pts):
    return dist(pts[THUMB_TIP], pts[8]) / dist(pts[WRIST], pts[PALM_CENTER])


def classify(pts, pinch_threshold=0.25):
    up = fingers_up(pts)
    # Pinch needs at least one other finger up, otherwise a fist looks like a pinch
    if pinch_ratio(pts) < pinch_threshold and any(up[2:]):
        return "PINCH"
    if not any(up[1:]):
        return "FIST"
    if all(up[1:]):
        return "OPEN_PALM"
    if up[1] and up[2] and not up[3] and not up[4]:
        return "TWO_FINGERS"
    return "NONE"