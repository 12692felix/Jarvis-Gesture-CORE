"""Windows volume control wrapper using pycaw."""
import logging
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

logger = logging.getLogger(__name__)

class VolumeController:
    def __init__(self):
        try:
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            self.volume = cast(interface, POINTER(IAudioEndpointVolume))
        except Exception as e:
            logger.error(f"Failed to initialize volume control: {e}")
            self.volume = None

    def set_volume(self, level: float):
        """Level from 0.0 to 1.0"""
        if self.volume:
            try:
                self.volume.SetMasterVolumeLevelScalar(level, None)
            except Exception as e:
                logger.error(f"Failed to set volume: {e}")

    def get_volume(self) -> float:
        if self.volume:
            try:
                return self.volume.GetMasterVolumeLevelScalar()
            except:
                pass
        return 0.0