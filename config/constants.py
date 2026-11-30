"""Global constants. No magic numbers elsewhere in the codebase."""
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent
CONFIG_DIR = ROOT_DIR / "config"
FRONTEND_DIR = ROOT_DIR / "frontend"

DEFAULT_PORT = 8765
WS_BROADCAST_HZ = 30