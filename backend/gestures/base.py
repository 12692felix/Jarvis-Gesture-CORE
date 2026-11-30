"""Base classes for gesture recognition."""
from dataclasses import dataclass
from typing import List
from backend.models.schemas import Landmark

@dataclass
class GestureResult:
    name: str
    confidence: float
    meta: dict = None

class BaseGesture:
    """Abstract base class for all gestures."""
    name = "unknown"

    def detect(self, landmarks: List[Landmark]) -> GestureResult:
        """Takes normalized landmarks, returns a GestureResult."""
        raise NotImplementedError