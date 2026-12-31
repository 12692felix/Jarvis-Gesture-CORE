# JARVIS Gesture Core

A local, privacy-first, CPU-optimized hand-gesture control system for Windows laptops. Built with FastAPI, OpenCV, MediaPipe Hands, and a Stark-Neon Fusion web HUD, it delivers smooth 25+ FPS air-mouse, media, and system control with zero cloud dependencies.

## Features

- **100% Local & CPU-Optimized:** Runs smoothly on standard integrated graphics (tuned for HP EliteBook 840 G3, 16 GB RAM) using threaded capture, bounded frame queues, adaptive frame skipping, and One-Euro landmark smoothing.
- **High-Accuracy Gesture Engine:** Dwell-time confirmation, debouncing, hysteresis, confidence scoring, Engage/Arm safety pose, Safe Mode, and a global kill-switch hotkey.
- **Custom Gesture Recorder:** Record custom hand poses and bind them to apps, hotkeys, or scripts.
- **Stark-Neon Fusion HUD:** Real-time 21-point hand skeleton overlay, circular system gauges, live Active Function table, gesture log, system health strip, Focus Mode, and 3 switchable themes (`Fusion`, `Neon Jarvis`, `Stark Industries`).
- **Extensible & Persistent:** Plugin-style Python actions, JSON config persistence, profile switching (`Work`, `Presentation`, `Media`, `Gaming`), optional local TTS/SFX, and camera auto-recovery.

## Gesture Cheat Sheet

| Gesture | Action |
| :--- | :--- |
| **Raised Open Palm (1s)** | Engage / Arm system |
| **Pinch (Thumb–Index)** | Continuous Volume control |
| **Other Hand Pinch / Vertical Drag** | Continuous Brightness control |
| **Open Palm (0.5s)** | Play / Pause media |
| **Closed Fist (0.5s)** | Mute / Unmute audio |
| **Swipe Left / Right** | Previous / Next tab or slide |
| **Two Fingers Up / Down** | Smooth Scroll |
| **Index Point** | Air-mouse cursor |
| **Quick Pinch & Release / Hold** | Click / Drag |
| **Thumbs Up** | Confirm |
| **Peace Sign** | User-assigned custom action |

## Tech Stack

- **Backend:** Python 3.10+, FastAPI, WebSockets, OpenCV, MediaPipe Hands
- **System Control:** `pyautogui`, `pycaw`, `screen-brightness-control`
- **Frontend:** Vanilla HTML5 / CSS3 / JS + Canvas (served locally by FastAPI)

## Quick Start

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/your-username/jarvis-gesture-core.git](https://github.com/your-username/jarvis-gesture-core.git)
   cd jarvis-gesture-core
