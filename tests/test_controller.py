from controller import HoldTrigger


def test_fires_after_hold():
    t = HoldTrigger(hold_time=0.5, cooldown=1.0)
    assert t.update("FIST", 0.0) == (False, 0.0)
    fired, progress = t.update("FIST", 0.3)
    assert not fired and 0 < progress < 1
    fired, _ = t.update("FIST", 0.6)
    assert fired


def test_interrupted_hold_resets():
    t = HoldTrigger(hold_time=0.5, cooldown=1.0)
    t.update("FIST", 0.0)
    t.update(None, 0.2)
    t.update("FIST", 0.3)
    fired, _ = t.update("FIST", 0.7)  # only 0.4s since restart
    assert not fired


def test_must_release_before_refire():
    t = HoldTrigger(hold_time=0.5, cooldown=1.0)
    t.update("FIST", 0.0)
    assert t.update("FIST", 0.6)[0]
    for now in (2.0, 3.0, 4.0):
        assert t.update("FIST", now)[0] is False


def test_refires_after_release_and_cooldown():
    t = HoldTrigger(hold_time=0.5, cooldown=1.0)
    t.update("FIST", 0.0)
    assert t.update("FIST", 0.6)[0]
    t.update(None, 2.0)          # release
    t.update("FIST", 2.1)        # start holding again
    assert t.update("FIST", 2.7)[0]