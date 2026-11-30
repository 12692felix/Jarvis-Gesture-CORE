from backend.gestures.base import BaseGesture, GestureResult
from backend.models.schemas import Landmark

class PeaceGesture(BaseGesture):
    name = "peace"

    def detect(self, landmarks: list[Landmark]) -> GestureResult:
        # Index and middle up, ring and pinky down
        if (landmarks[8].y < landmarks[6].y and 
            landmarks[12].y < landmarks[10].y and 
            landmarks[16].y > landmarks[14].y and 
            landmarks[20].y > landmarks[18].y):
            return GestureResult(name=self.name, confidence=0.9)
        return GestureResult(name=self.name, confidence=0.0)