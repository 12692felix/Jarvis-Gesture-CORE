"""Background thread for executing system actions without blocking the UI."""
import queue
import threading
import logging
import time
import ctypes
import pyautogui
from backend.system.volume import VolumeController
from backend.system import media

logger = logging.getLogger(__name__)

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0

class ActionExecutor:
    def __init__(self):
        self.queue = queue.Queue()
        self.volume_ctrl = VolumeController()
        self.stopped = False
        self.previous_volume = 0.5
        
        # Continuous state
        self.continuous_state = {
            "volume_active": False,
            "mouse_active": False,
            "mouse_x": 0,
            "mouse_y": 0,
            "volume_level": 0.5
        }
        self.screen_w, self.screen_h = pyautogui.size()
        self.last_vol_time = 0.0

    def start(self):
        threading.Thread(target=self._run, daemon=True).start()
        return self

    def dispatch(self, gesture_name: str):
        self.queue.put(gesture_name)

    def update_continuous(self, continuous_data: dict):
        self.continuous_state.update(continuous_data)

    def _run(self):
        while not self.stopped:
            try:
                gesture = self.queue.get(timeout=0.01)
                self._execute_discrete(gesture)
            except queue.Empty:
                pass
            
            self._execute_continuous()

    def _execute_continuous(self):
        # 1. Continuous Volume
        if self.continuous_state["volume_active"]:
            now = time.time()
            # Throttle volume changes to 10Hz (100ms) to prevent audio driver lag
            if now - self.last_vol_time > 0.1:
                vol = self.continuous_state.get("volume_level", 0.5)
                self.volume_ctrl.set_volume(vol)
                self.last_vol_time = now
            
        # 2. Air Mouse (Using ctypes for 0ms latency)
        if self.continuous_state["mouse_active"]:
            nx = self.continuous_state["mouse_x"]
            ny = self.continuous_state["mouse_y"]
            
            # Map hand range [0.15, 0.85] to screen resolution
            # We use a tighter margin to prevent you from having to reach the very edge of the camera
            nx = max(0.15, min(0.85, nx))
            ny = max(0.15, min(0.85, ny))
            
            target_x = int((nx - 0.15) / 0.7 * self.screen_w)
            target_y = int((ny - 0.15) / 0.7 * self.screen_h)
            
            # Native Windows mouse move (Instant)
            ctypes.windll.user32.SetCursorPos(target_x, target_y)

    def _execute_discrete(self, gesture: str):
        logger.info(f"EXECUTING ACTION: {gesture}")
        try:
            if gesture == "fist":
                current = self.volume_ctrl.get_volume()
                if current > 0:
                    self.previous_volume = current
                    self.volume_ctrl.set_volume(0.0)
                else:
                    self.volume_ctrl.set_volume(self.previous_volume)
            elif gesture == "open_palm":
                media.play_pause()
            elif gesture == "swipe_left":
                pyautogui.hotkey('ctrl', 'shift', 'tab')
            elif gesture == "swipe_right":
                pyautogui.hotkey('ctrl', 'tab')
            elif gesture == "scroll_up":
                pyautogui.scroll(300)
            elif gesture == "scroll_down":
                pyautogui.scroll(-300)
            elif gesture == "thumbs_up":
                pyautogui.press('enter')
            elif gesture == "peace":
                pyautogui.press('space')
        except Exception as e:
            logger.error(f"Failed to execute {gesture}: {e}")

    def stop(self):
        self.stopped = True