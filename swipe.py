from collections import deque


class SwipeDetector:
    def __init__(self, window=0.4, min_dist=0.30, max_vertical=0.15):
        self.window = window
        self.min_dist = min_dist
        self.max_vertical = max_vertical
        self.history = deque()  # (time, x, y)

    def reset(self):
        self.history.clear()

    def update(self, x, y, now):
        self.history.append((now, x, y))
        while self.history and now - self.history[0][0] > self.window:
            self.history.popleft()
        if len(self.history) < 4:
            return None
        _, x0, y0 = self.history[0]
        dx, dy = x - x0, y - y0
        if abs(dx) > self.min_dist and abs(dy) < self.max_vertical:
            self.history.clear()
            return "SWIPE_RIGHT" if dx > 0 else "SWIPE_LEFT"
        return None