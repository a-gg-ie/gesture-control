class HoldTrigger:
    def __init__(self, hold_time=0.6, cooldown=1.0):
        self.hold_time = hold_time
        self.cooldown = cooldown
        self.current = None
        self.start = 0.0
        self.last_fire = float("-inf")
        self.locked = None  # gesture that just fired; must be released first

    def update(self, gesture, now):
        """Returns (fired, progress 0..1)."""
        if gesture != self.locked:
            self.locked = None
        if gesture is None or gesture == self.locked or now - self.last_fire < self.cooldown:
            self.current = None
            return False, 0.0
        if gesture != self.current:
            self.current = gesture
            self.start = now
            return False, 0.0
        progress = min((now - self.start) / self.hold_time, 1.0)
        if progress >= 1.0:
            self.last_fire = now
            self.locked = gesture
            self.current = None
            return True, 1.0
        return False, progress