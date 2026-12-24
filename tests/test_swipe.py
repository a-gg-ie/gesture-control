from swipe import SwipeDetector


def run_path(xs, y=0.5, dt=0.05):
    s, result = SwipeDetector(), None
    for i, x in enumerate(xs):
        result = s.update(x, y, now=i * dt) or result
    return result


def test_swipe_right():
    assert run_path([0.2 + 0.06 * i for i in range(8)]) == "SWIPE_RIGHT"


def test_swipe_left():
    assert run_path([0.8 - 0.06 * i for i in range(8)]) == "SWIPE_LEFT"


def test_small_movement_ignored():
    assert run_path([0.5 + 0.005 * i for i in range(8)]) is None


def test_vertical_movement_ignored():
    s, result = SwipeDetector(), None
    for i in range(8):
        # moves sideways AND a lot up: should not count as a swipe
        result = s.update(0.2 + 0.06 * i, 0.2 + 0.06 * i, now=i * 0.05) or result
    assert result is None