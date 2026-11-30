import time
from collections import deque
from backend.gestures.base import BaseGesture, GestureResult
from backend.models.schemas import Landmark

class SwipeGesture(BaseGesture):
    name = "swipe"

    def __init__(self):
        self.history = deque(maxlen=10) # Keep last 10 frames
        self.last_time = time.time()

    def detect(self, landmarks: list[Landmark]) -> GestureResult:
        now = time.time()
        wrist_x = landmarks[0].x
        self.history.append((wrist_x, now))
        
        if len(self.history) < 5:
            return GestureResult(name=self.name, confidence=0.0)

        # Calculate velocity
        oldest_x, oldest_time = self.history[0]
        dt = now - oldest_time
        if dt < 0.1: return GestureResult(name=self.name, confidence=0.0)
        
        dx = wrist_x - oldest_x
        velocity = dx / dt

        if velocity > 2.5: # Fast right
            self.history.clear()
            return GestureResult(name="swipe_right", confidence=0.9)
        elif velocity < -2.5: # Fast left
            self.history.clear()
            return GestureResult(name="swipe_left", confidence=0.9)

        return GestureResult(name=self.name, confidence=0.0)