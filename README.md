# Telekinesis

A macOS Python program that allows you to control your desktop using hand gestures. Using your camera and MediaPipe's hand tracking, you can move your cursor, click, and even drag windows without touching your mouse.

## Features

- **Cursor Control**: Tracks your right hand to move the mouse cursor.
- **Intuitive Gestures**:
    - **Clicking**: Curl your index and middle fingers for a left-click, curl your thumb for a right-click.
    - **Window Dragging**: Pinch your thumb and index fingers to grab and move the frontmost window.
    - **Smart Pause**: Open your palm (all 5 fingers up) to pause tracking for 2 seconds.

## Getting Started

### Prerequisites

- **macOS**: This project uses macOS-specific APIs for advanced window manipulation.
- **Python 3.10+**
- **Camera**: A built-in or external webcam.

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/telekinesis.git
   cd telekinesis
   ```

2. **Set up a virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install opencv-python mediapipe pyautogui pyobjc-framework-Quartz pyobjc-framework-AppKit
   ```

4. **Required Model**:
   Ensure `hand_landmarker.task` is in the project root. The program will attempt to download it automatically if it's missing, or you can manually download it from the [MediaPipe website](https://developers.google.com/mediapipe/solutions/vision/hand_landmarker#models).

### Permissions

To function correctly, the terminal or IDE you are using must have the following permissions:
- **Camera**: To see your hand.
- **Accessibility**: (System Settings > Privacy & Security > Accessibility) To control the mouse and windows.
---