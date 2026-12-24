from gestures import classify


def make_hand():
    """An open right palm facing the camera, fingers up (x, y normalized)."""
    return [
        (0.50, 0.90),                                            # 0 wrist
        (0.42, 0.82), (0.37, 0.76), (0.33, 0.71), (0.29, 0.67),  # thumb 1-4
        (0.44, 0.65), (0.44, 0.55), (0.44, 0.48), (0.44, 0.42),  # index 5-8
        (0.50, 0.63), (0.50, 0.52), (0.50, 0.45), (0.50, 0.38),  # middle 9-12
        (0.56, 0.65), (0.56, 0.55), (0.56, 0.48), (0.56, 0.42),  # ring 13-16
        (0.62, 0.68), (0.62, 0.60), (0.62, 0.54), (0.62, 0.49),  # pinky 17-20
    ]


def fold(pts, *tips):
    """Curl the given fingertips back toward the palm."""
    for tip in tips:
        x = pts[tip - 2][0]  # x of that finger's PIP joint
        pts[tip] = (x, 0.78)
    return pts


def fold_thumb(pts):
    pts[4] = (0.47, 0.75)
    return pts


def test_open_palm():
    assert classify(make_hand()) == "OPEN_PALM"


def test_fist():
    pts = fold_thumb(fold(make_hand(), 8, 12, 16, 20))
    assert classify(pts) == "FIST"


def test_two_fingers():
    pts = fold_thumb(fold(make_hand(), 16, 20))
    assert classify(pts) == "TWO_FINGERS"


def test_pinch():
    pts = make_hand()
    pts[4] = (0.44, 0.43)  # thumb tip right next to index tip
    assert classify(pts) == "PINCH"