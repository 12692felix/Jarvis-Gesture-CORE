"""Media control wrapper using pyautogui."""
import pyautogui
import logging

logger = logging.getLogger(__name__)

# Disable pyautogui failsafe (moving mouse to corner kills it) and pause
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0

def play_pause():
    try:
        pyautogui.press('playpause')
    except Exception as e:
        logger.error(f"Media play/pause failed: {e}")

def next_track():
    try:
        pyautogui.press('nexttrack')
    except Exception as e:
        logger.error(f"Media next track failed: {e}")

def prev_track():
    try:
        pyautogui.press('prevtrack')
    except Exception as e:
        logger.error(f"Media prev track failed: {e}")