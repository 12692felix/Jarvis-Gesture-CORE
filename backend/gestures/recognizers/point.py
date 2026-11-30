import math
from backend.gestures.base import BaseGesture, GestureResult
from backend.models.schemas import Landmark

class IndexPointGesture(BaseGesture):
    name = "index_point"

    def detect(self, landmarks: list[Landmark]) -> GestureResult:
        dist_5_8 = math.hypot(landmarks[8].x - landmarks[5].x, landmarks[8].y - landmarks[5].y)
        
        if (dist_5_8 > 0.1 and 
            landmarks[8].y < landmarks[6].y and 
            landmarks[12].y > landmarks[10].y and 
            landmarks[16].y > landmarks[14].y and 
            landmarks[20].y > landmarks[18].y):
            
            # Return the X/Y position of the index tip for the mouse
            return GestureResult(
                name=self.name, 
                confidence=0.9, 
                meta={"x": landmarks[8].x, "y": landmarks[8].y}
            )
        return GestureResult(name=self.name, confidence=0.0)