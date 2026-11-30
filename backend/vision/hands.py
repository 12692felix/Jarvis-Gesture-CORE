"""MediaPipe Hands inference thread."""
import cv2
import mediapipe as mp
import time
import logging
import queue
import threading
from backend.models.schemas import HandData, Landmark, FrameData
from backend.vision.smoothing import OneEuroFilter
from backend.gestures.classifier import GestureClassifier
from backend.actions.executor import ActionExecutor

logger = logging.getLogger(__name__)

class VisionEngine:
    def __init__(self, camera_stream, broadcast_queue):
        self.camera = camera_stream
        self.broadcast_queue = broadcast_queue
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.6
        )
        self.stopped = False
        
        # We need separate filters for X and Y to smooth the Air Mouse properly
        self.filters_x = {"Left": {}, "Right": {}}
        self.filters_y = {"Left": {}, "Right": {}}
        
        # Initialize Gesture Brain
        self.classifier = GestureClassifier()
        # Initialize Action Executor (The Muscles)
        self.executor = ActionExecutor().start()

    def start(self):
        threading.Thread(target=self.run, daemon=True).start()
        return self

    def run(self):
        while not self.stopped:
            frame = self.camera.read()
            if frame is None:
                continue

            # Flip horizontally for mirror effect, convert to RGB
            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Inference
            results = self.hands.process(rgb_frame)
            
            hands_data = []
            if results.multi_hand_landmarks:
                current_time = time.time() # Get time once per frame
                
                for idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
                    handedness = results.multi_handedness[idx].classification[0].label
                    conf = results.multi_handedness[idx].classification[0].score
                    
                    landmarks = []
                    for i, lm in enumerate(hand_landmarks.landmark):
                        # Initialize separate X/Y filters if they don't exist
                        if i not in self.filters_x[handedness]:
                            self.filters_x[handedness][i] = OneEuroFilter()
                            self.filters_y[handedness][i] = OneEuroFilter()
                        
                        # Apply One-Euro smoothing to BOTH axes
                        smoothed_x = self.filters_x[handedness][i](lm.x, current_time)
                        smoothed_y = self.filters_y[handedness][i](lm.y, current_time)
                        
                        landmarks.append(Landmark(x=smoothed_x, y=smoothed_y, z=lm.z))
                        
                    hands_data.append(HandData(
                        handedness=handedness, 
                        confidence=conf, 
                        landmarks=landmarks
                    ))

            # --- GESTURE ENGINE ---
            # Unpack all 5 values, including the continuous_data
            fired_gesture, sys_state, gesture_conf, gesture_stats, continuous_data = self.classifier.process(hands_data)
            
            # --- CONTINUOUS ACTIONS (Volume / Air Mouse) ---
            if continuous_data:
                self.executor.update_continuous(continuous_data)

            # --- DISCRETE ACTIONS (Play/Pause, Clicks, etc.) ---
            if fired_gesture:
                logger.info(f"FIRED: {fired_gesture.upper()} (Conf: {gesture_conf:.2f})")
                self.executor.dispatch(fired_gesture)

            # Package and broadcast to Frontend
            frame_data = FrameData(
                hands=hands_data, 
                timestamp=time.time(),
                system_state=sys_state,
                fired_gesture=fired_gesture,
                gesture_confidence=gesture_conf,
                gesture_stats=gesture_stats
            )
            
            # Drop stale broadcasts
            if self.broadcast_queue.full():
                try:
                    self.broadcast_queue.get_nowait()
                except queue.Empty:
                    pass
            self.broadcast_queue.put(frame_data)

    def stop(self):
        self.stopped = True
        self.executor.stop()
        self.hands.close()