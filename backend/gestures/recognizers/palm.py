"""Open palm detection based on finger extension."""
from backend.gestures.base import BaseGesture, GestureResult
from backend.models.schemas import Landmark

class OpenPalmGesture(BaseGesture):
    name = "open_palm"

    def detect(self, landmarks: list[Landmark]) -> GestureResult:
        # Check if fingers are extended. In MediaPipe, y=0 is top of screen, y=1 is bottom.
        # So a finger is "up" if the TIP (e.g., 8) has a lower Y than the PIP joint (e.g., 6).
        
        # Index (8 vs 6), Middle (12 vs 10), Ring (16 vs 14), Pinky (20 vs 18)
        fingers_up = 0
        if landmarks[8].y < landmarks[6].y: fingers_up += 1
        if landmarks[12].y < landmarks[10].y: fingers_up += 1
        if landmarks[16].y < landmarks[14].y: fingers_up += 1
        if landmarks[20].y < landmarks[18].y: fingers_up += 1
        
        # Thumb is sideways, check if tip (4) is further out than IP joint (3)
        if abs(landmarks[4].x - landmarks[0].x) > abs(landmarks[3].x - landmarks[0].x):
            fingers_up += 1

        if fingers_up >= 4:
            return GestureResult(name=self.name, confidence=fingers_up / 5.0)
            
        return GestureResult(name=self.name, confidence=0.0)