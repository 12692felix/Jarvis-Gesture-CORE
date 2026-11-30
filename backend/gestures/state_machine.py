"""Manages system engagement and dwell timers."""
import time
import logging
from enum import Enum
from datetime import datetime
from backend.models.schemas import GestureStat

logger = logging.getLogger(__name__)

class SystemState(Enum):
    DISARMED = "DISARMED"
    ARMING = "ARMING"
    ARMED = "ARMED"
    SAFE = "SAFE"

class GestureStateMachine:
    def __init__(self):
        self.state = SystemState.DISARMED
        self.arm_start_time = None
        self.ARM_DWELL_TIME = 1.0
        
        self.active_gesture = None
        self.gesture_start_time = None
        self.ACTION_DWELL_TIME = 0.3
        
        self.last_fired_time = 0.0
        self.COOLDOWN_TIME = 0.8 
        self.needs_release = False 
        
        # Stats Tracking
        self.all_gestures = ["pinch", "open_palm", "fist", "index_point", "peace", "thumbs_up", "swipe_left", "swipe_right", "scroll_up", "scroll_down"]
        self.stats = {g: {"trigger_count": 0, "last_triggered": "--:--:--"} for g in self.all_gestures}

    def get_all_stats(self, current_confidences: dict) -> list[GestureStat]:
        """Generates the full list of stats for the frontend table."""
        stats_list = []
        for g in self.all_gestures:
            conf = current_confidences.get(g, 0.0)
            
            # Determine state string
            state_str = "Idle"
            if conf > 0.5:
                state_str = "Detecting"
            if g == self.active_gesture:
                state_str = "Active"
            if g == "open_palm" and self.state in [SystemState.ARMING, SystemState.ARMED]:
                state_str = "Active"
            if g == "fist" and self.state == SystemState.SAFE:
                state_str = "Active"

            stats_list.append(GestureStat(
                name=g,
                confidence=conf,
                state=state_str,
                trigger_count=self.stats[g]["trigger_count"],
                last_triggered=self.stats[g]["last_triggered"]
            ))
        return stats_list

    def update(self, detected_gesture: str, confidence: float) -> str:
        current_time = time.time()
        fired_gesture = None

        # 1. Handle Engage / Disengage
        if detected_gesture == "open_palm" and confidence > 0.8:
            if self.state == SystemState.DISARMED:
                if self.arm_start_time is None:
                    self.arm_start_time = current_time
                elif current_time - self.arm_start_time > self.ARM_DWELL_TIME:
                    self.state = SystemState.ARMED
                    logger.info("SYSTEM ARMED")
            elif self.state == SystemState.SAFE:
                self.state = SystemState.ARMED
                logger.info("SYSTEM RE-ARMED")
        else:
            if self.state == SystemState.DISARMED:
                self.arm_start_time = None
        
        # Disengage if fist is held (Safe Mode)
        if detected_gesture == "fist" and confidence >= 0.75 and self.state == SystemState.ARMED:
            self.state = SystemState.SAFE
            self.active_gesture = None
            logger.info("SYSTEM SAFE MODE ENGAGED")

        # 2. Handle Action Gestures
        if self.state == SystemState.ARMED:
            if current_time - self.last_fired_time < self.COOLDOWN_TIME:
                return None

            if detected_gesture and detected_gesture not in ["open_palm", "fist"]:
                if self.needs_release:
                    if confidence < 0.2: 
                        self.needs_release = False 
                    else:
                        self.active_gesture = None
                        return None 

                if self.active_gesture != detected_gesture:
                    self.active_gesture = detected_gesture
                    self.gesture_start_time = current_time
                elif current_time - self.gesture_start_time > self.ACTION_DWELL_TIME:
                    fired_gesture = detected_gesture
                    self.last_fired_time = current_time
                    self.needs_release = True 
                    self.active_gesture = None 
                    
                    # Update Stats
                    if fired_gesture in self.stats:
                        self.stats[fired_gesture]["trigger_count"] += 1
                        self.stats[fired_gesture]["last_triggered"] = datetime.now().strftime("%H:%M:%S")
            else:
                self.active_gesture = None
                if confidence < 0.1:
                    self.needs_release = False
                
        return fired_gesture