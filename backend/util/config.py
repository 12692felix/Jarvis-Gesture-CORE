"""Configuration loader and manager."""
import json
import logging
from pathlib import Path
from typing import Any, Dict
import yaml

from config.constants import CONFIG_DIR

logger = logging.getLogger(__name__)

class ConfigManager:
    """Loads defaults.yaml, merges user.json, and provides typed access."""
    
    def __init__(self) -> None:
        self._config: Dict[str, Any] = {}
        self._user_config_path = CONFIG_DIR / "user.json"
        self.load()

    def load(self) -> None:
        defaults_path = CONFIG_DIR / "defaults.yaml"
        try:
            with open(defaults_path, "r", encoding="utf-8") as f:
                self._config = yaml.safe_load(f) or {}
        except Exception as e:
            logger.error(f"Failed to load defaults.yaml: {e}")
            self._config = {}

        if self._user_config_path.exists():
            try:
                with open(self._user_config_path, "r", encoding="utf-8") as f:
                    user_config = json.load(f)
                    self._deep_merge(self._config, user_config)
            except Exception as e:
                logger.error(f"Failed to load user.json: {e}")

    def _deep_merge(self, base: dict, override: dict) -> None:
        for key, value in override.items():
            if isinstance(value, dict) and key in base and isinstance(base[key], dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value

    def get(self, key_path: str, default: Any = None) -> Any:
        """Access config via dot notation (e.g., 'camera.fps')."""
        keys = key_path.split(".")
        val = self._config
        for k in keys:
            if isinstance(val, dict) and k in val:
                val = val[k]
            else:
                return default
        return val

    def save_user_overrides(self, updates: dict) -> None:
        """Persists user settings to disk."""
        current_user = {}
        if self._user_config_path.exists():
            with open(self._user_config_path, "r", encoding="utf-8") as f:
                current_user = json.load(f)
        
        self._deep_merge(current_user, updates)
        with open(self._user_config_path, "w", encoding="utf-8") as f:
            json.dump(current_user, f, indent=4)
        self.load()  # Reload merged state

config = ConfigManager()