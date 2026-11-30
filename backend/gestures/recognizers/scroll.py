import time
from collections import deque
from backend.gestures.base import BaseGesture, GestureResult
from backend.models.schemas import Landmark

class ScrollGesture(BaseGesture):
    name = "scroll"

    def __init__(self):
        self.history = deque(maxlen=10)

    def detect(self, landmarks: list[Landmark]) -> GestureResult:
        # Check for two fingers up (Index and Middle)
        is_two_fingers = (landmarks[8].y < landmarks[6].y and 
                          landmarks[12].y < landmarks[10].y and 
                          landmarks[16].y > landmarks[14].y)

        if not is_two_fingers:
            self.history.clear()
            return GestureResult(name=self.name, confidence=0.0)

        now = time.time()
        mid_y = landmarks[12].y
        self.history.append((mid_y, now))

        if len(self.history) < 5:
            return GestureResult(name=self.name, confidence=0.0)

        oldest_y, oldest_time = self.history[0]
        dt = now - oldest_time
        if dt < 0.1: return GestureResult(name=self.name, confidence=0.0)
        
        dy = mid_y - oldest_y
        velocity = dy / dt

        if velocity < -1.5: # Moving up
            self.history.clear()
            return GestureResult(name="scroll_up", confidence=0.9)
        elif velocity > 1.5: # Moving down
            self.history.clear()
            return GestureResult(name="scroll_down", confidence=0.9)

        return GestureResult(name=self.name, confidence=0.0)