"""Landmark normalization for consistent gesture recognition."""
import math
from typing import List
from backend.models.schemas import Landmark

def normalize_landmarks(landmarks: List[Landmark]) -> List[Landmark]:
    """Translates to wrist origin and scales by palm size."""
    if not landmarks:
        return []
    
    wrist = landmarks[0]
    # Scale based on distance from wrist to middle finger MCP (landmark 9)
    middle_mcp = landmarks[9]
    palm_size = math.sqrt((middle_mcp.x - wrist.x)**2 + (middle_mcp.y - wrist.y)**2)
    
    if palm_size < 0.001: # Prevent division by zero
        palm_size = 0.001

    normalized = []
    for lm in landmarks:
        nx = (lm.x - wrist.x) / palm_size
        ny = (lm.y - wrist.y) / palm_size
        nz = (lm.z - wrist.z) / palm_size
        normalized.append(Landmark(x=nx, y=ny, z=nz))
        
    return normalized