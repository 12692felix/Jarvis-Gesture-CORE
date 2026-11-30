"""Combines recognizers and manages state."""
from backend.gestures.recognizers.pinch import PinchGesture
from backend.gestures.recognizers.palm import OpenPalmGesture
from backend.gestures.recognizers.fist import FistGesture
from backend.gestures.recognizers.point import IndexPointGesture
from backend.gestures.recognizers.peace import PeaceGesture
from backend.gestures.recognizers.thumb import ThumbsUpGesture
from backend.gestures.recognizers.swipe import SwipeGesture
from backend.gestures.recognizers.scroll import ScrollGesture
from backend.gestures.state_machine import GestureStateMachine, SystemState
from backend.models.schemas import HandData

class GestureClassifier:
    def __init__(self):
        self.recognizers = [
            PinchGesture(), OpenPalmGesture(), FistGesture(), IndexPointGesture(),
            PeaceGesture(), ThumbsUpGesture(), SwipeGesture(), ScrollGesture()
        ]
        self.state_machine = GestureStateMachine()

    def process(self, hands: list[HandData]):
        if not hands:
            stats = self.state_machine.get_all_stats({})
            return None, self.state_machine.state.value, 0.0, stats, {}

        main_hand = hands[0]
        confidences = {}
        best_gesture = None
        highest_conf = 0.0
        best_result_meta = None

        for rec in self.recognizers:
            result = rec.detect(main_hand.landmarks)
            confidences[result.name] = result.confidence
            if result.confidence > highest_conf:
                highest_conf = result.confidence
                best_gesture = result.name
                best_result_meta = result.meta

        fired_gesture = self.state_machine.update(best_gesture, highest_conf)
        stats = self.state_machine.get_all_stats(confidences)
        
        # CONTINUOUS CONTROLS
        continuous_data = {}
        if self.state_machine.state == SystemState.ARMED:
            if best_gesture == "pinch" and highest_conf > 0.4:
                continuous_data = {"volume_active": True, "volume_level": best_result_meta["volume"]}
            elif best_gesture == "index_point" and highest_conf > 0.4:
                continuous_data = {"mouse_active": True, "mouse_x": best_result_meta["x"], "mouse_y": best_result_meta["y"]}

        # If we aren't actively doing a continuous gesture, turn off the flags
        if best_gesture != "pinch":
            continuous_data["volume_active"] = False
        if best_gesture != "index_point":
            continuous_data["mouse_active"] = False

        return fired_gesture, self.state_machine.state.value, highest_conf, stats, continuous_data