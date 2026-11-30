import math
from backend.gestures.base import BaseGesture, GestureResult
from backend.models.schemas import Landmark

class PinchGesture(BaseGesture):
    name = "pinch"

    def detect(self, landmarks: list[Landmark]) -> GestureResult:
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        
        dist = math.sqrt((thumb_tip.x - index_tip.x)**2 + (thumb_tip.y - index_tip.y)**2)
        
        # If dist is < 0.25, the hand is in a "volume adjusting" pose
        if dist < 0.25:
            confidence = max(0.0, 1.0 - (dist / 0.25))
            
            # Map distance 0.01 (fully pinched) to 0.20 (wide open) -> Volume 0.0 to 1.0
            vol_level = max(0.0, min(1.0, (dist - 0.01) / 0.19))
            
            return GestureResult(name=self.name, confidence=confidence, meta={"volume": vol_level})
            
        return GestureResult(name=self.name, confidence=0.0, meta={"volume": 0.0})