"""
main.py  —  Telekinesis main loop.
Tracks your hand, maps gestures to mouse actions. Press 'q' to quit.
"""

import cv2
import time
import pyautogui
from hand_tracker import HandTracker
from mouse_controller import MouseController

CAM_W, CAM_H = 640, 480

def main():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  CAM_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)

    tracker   = HandTracker(detection_con=0.8, tracking_con=0.8)
    screen_w, screen_h = pyautogui.size()
    mouse_ctrl = MouseController(screen_w, screen_h)

    print("Telekinesis started — press 'q' in the camera window to quit.")
    print("NOTE: Grant your terminal Accessibility + Camera permissions in")
    print("      System Settings > Privacy & Security.")

    while True:
        ok, img = cap.read()
        if not ok:
            break

        img   = cv2.flip(img, 1)
        ts    = int(time.time() * 1000)
        img   = tracker.process(img, ts)
        state = tracker.get_gestures()

        mouse_ctrl.process_state(state, CAM_W, CAM_H)

        label = "PINCH (DRAG)" if state["pinch"] \
           else "LEFT CLICK"   if state["left_click"] \
           else "RIGHT CLICK"  if state["right_click"] \
           else "TRACKING"
        cv2.putText(img, label, (10, 45),
                    cv2.FONT_HERSHEY_PLAIN, 2, (255, 80, 0), 3)

        cv2.imshow("Telekinesis", img)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
