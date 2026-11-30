"""FastAPI Application entry point."""
import logging
import asyncio
import queue
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend.util.logging import setup_logging
from backend.util.config import config
from config.constants import FRONTEND_DIR
from backend.capture.camera import CameraStream
from backend.vision.hands import VisionEngine
from backend.server.ws_events import router as ws_router, manager

setup_logging()
logger = logging.getLogger(__name__)

# Thread-safe queue for cross-thread communication
frame_queue = queue.Queue(maxsize=2)
camera_stream = None
vision_engine = None

async def broadcaster_loop():
    """Pulls frames from the thread queue and sends them to WebSockets."""
    while True:
        try:
            # Non-blocking get, drop frame if empty
            try:
                frame_data = frame_queue.get_nowait()
                await manager.broadcast(frame_data)
            except queue.Empty:
                pass
            # Yield control to the event loop (approx 30 FPS)
            await asyncio.sleep(0.033)
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Broadcaster error: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for startup and shutdown tasks."""
    global camera_stream, vision_engine
    logger.info("JARVIS GESTURE CORE starting up...")
    
    # Start Camera Thread
    camera_stream = CameraStream(src=0).start()
    
    # Start Vision Thread
    vision_engine = VisionEngine(camera_stream, frame_queue).start()
    
    # Start async broadcaster task
    broadcast_task = asyncio.create_task(broadcaster_loop())
    
    yield
    
    logger.info("JARVIS GESTURE CORE shutting down gracefully...")
    broadcast_task.cancel()
    if vision_engine: vision_engine.stop()
    if camera_stream: camera_stream.stop()

app = FastAPI(title="Jarvis Gesture Core", lifespan=lifespan)

# Include WebSocket Router
app.include_router(ws_router)

@app.get("/api/health")
async def health_check():
    return {"status": "ok", "theme": config.get("system.theme")}

# Mount frontend
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
