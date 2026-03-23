"""
test_tracking.py  —  Visual sanity-check for hand gesture detection.
Run this first to make sure gestures are recognised correctly before
enabling mouse control in main.py.
"""

import cv2
import time
from hand_tracker import HandTracker

def main():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    tracker = HandTracker(detection_con=0.8, tracking_con=0.8)
    ptime = 0
    print("Test mode — press 'q' to quit.")

    while True:
        ok, img = cap.read()
        if not ok:
            break

        img = cv2.flip(img, 1)                          #  mirror
        ts  = int(time.time() * 1000)                   #  ms timestamp (required by VIDEO mode)
        img = tracker.process(img, ts)
        state = tracker.get_gestures()

        #  Overlay
        if state["paused"]:
            #  Grey out the frame and show a big countdown
            overlay = img.copy()
            cv2.rectangle(overlay, (0, 0), (640, 480), (30, 30, 30), -1)
            cv2.addWeighted(overlay, 0.4, img, 0.6, 0, img)
            cv2.putText(img, f"PAUSED  {state['pause_left']}s",
                        (80, 250), cv2.FONT_HERSHEY_PLAIN, 3.5, (80, 200, 255), 4)
        else:
            if state["controller_pos"]:
                cv2.circle(img, state["controller_pos"], 12, (0, 255, 60), cv2.FILLED)
                cv2.putText(img, f"Controller: {state['controller_pos']}", 
                            (10, 100), cv2.FONT_HERSHEY_PLAIN, 1.5, (0, 255, 60), 2)

            label = "PINCH (DRAG)" if state["pinch"] \
               else "LEFT CLICK"   if state["left_click"] \
               else "RIGHT CLICK"  if state["right_click"] \
               else "TRACKING"
            cv2.putText(img, label, (10, 145),
                        cv2.FONT_HERSHEY_PLAIN, 2.2, (255, 80, 0), 3)

        if state["fingers_up"]:
            cv2.putText(img, f"Up: {state['fingers_up']}",
                        (10, 185), cv2.FONT_HERSHEY_PLAIN, 1.5, (255, 220, 0), 2)

        ctime = time.time()
        fps   = 1 / (ctime - ptime) if ptime else 0
        ptime = ctime
        cv2.putText(img, f"FPS {int(fps)}", (10, 50),
                    cv2.FONT_HERSHEY_PLAIN, 2, (200, 0, 255), 3)

        cv2.imshow("Telekinesis — Test Mode", img)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
