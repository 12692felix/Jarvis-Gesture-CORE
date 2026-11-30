"""Threaded camera capture to avoid blocking the UI."""
import cv2
import queue
import threading
import logging

logger = logging.getLogger(__name__)

class CameraStream:
    def __init__(self, src: int = 0, width: int = 640, height: int = 480):
        # Use CAP_DSHOW for faster startup on Windows
        self.stream = cv2.VideoCapture(src, cv2.CAP_DSHOW)
        self.stream.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.stream.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        
        if not self.stream.isOpened():
            logger.error(f"CRITICAL: Could not open camera {src}. Check privacy settings or physical shutter.")
            
        # Bounded queue drops old frames if inference is slow
        self.q = queue.Queue(maxsize=2) 
        self.stopped = False

    def start(self):
        threading.Thread(target=self.update, daemon=True).start()
        return self

    def update(self):
        while not self.stopped:
            if not self.q.full():
                grabbed, frame = self.stream.read()
                if not grabbed:
                    logger.error("Camera disconnected or failed to grab frame.")
                    self.stop()
                    break
                self.q.put(frame)

    def read(self):
        return self.q.get()

    def stop(self):
        self.stopped = True
        self.stream.release()