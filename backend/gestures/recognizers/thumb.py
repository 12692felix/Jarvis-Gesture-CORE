import math
from backend.gestures.base import BaseGesture, GestureResult
from backend.models.schemas import Landmark

class ThumbsUpGesture(BaseGesture):
    name = "thumbs_up"

    def detect(self, landmarks: list[Landmark]) -> GestureResult:
        # Check distance from Thumb MCP (2) to Thumb Tip (4)
        dist_2_4 = math.hypot(landmarks[4].x - landmarks[2].x, landmarks[4].y - landmarks[2].y)
        
        if (dist_2_4 > 0.1 and # Thumb is actually extended
            landmarks[4].y < landmarks[3].y and 
            landmarks[8].y > landmarks[6].y and 
            landmarks[12].y > landmarks[10].y and 
            landmarks[16].y > landmarks[14].y and 
            landmarks[20].y > landmarks[18].y):
            return GestureResult(name=self.name, confidence=0.9)
        return GestureResult(name=self.name, confidence=0.0)