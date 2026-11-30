"""Domain models for hand tracking."""
from pydantic import BaseModel
from typing import List, Optional

class Landmark(BaseModel):
    x: float
    y: float
    z: float

class HandData(BaseModel):
    handedness: str
    confidence: float
    landmarks: List[Landmark]

class GestureStat(BaseModel):
    name: str
    confidence: float
    state: str # "Idle", "Detecting", "Active"
    trigger_count: int
    last_triggered: str

class FrameData(BaseModel):
    hands: List[HandData]
    timestamp: float
    system_state: str = "DISARMED"
    fired_gesture: Optional[str] = None
    gesture_confidence: float = 0.0
    gesture_stats: List[GestureStat] = [] # <-- New