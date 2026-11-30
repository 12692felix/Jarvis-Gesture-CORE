"""Fist detection."""
from backend.gestures.base import BaseGesture, GestureResult
from backend.models.schemas import Landmark

class FistGesture(BaseGesture):
    name = "fist"

    def detect(self, landmarks: list[Landmark]) -> GestureResult:
        # A fist has all fingers curled down.
        # Finger is curled if TIP (e.g., 8) has a HIGHER Y than PIP (e.g., 6)
        fingers_curled = 0
        if landmarks[8].y > landmarks[6].y: fingers_curled += 1
        if landmarks[12].y > landmarks[10].y: fingers_curled += 1
        if landmarks[16].y > landmarks[14].y: fingers_curled += 1
        if landmarks[20].y > landmarks[18].y: fingers_curled += 1
        if landmarks[4].y > landmarks[3].y: fingers_curled += 1

        if fingers_curled >= 4:
            return GestureResult(name=self.name, confidence=fingers_curled / 5.0)
        return GestureResult(name=self.name, confidence=0.0)