import cv2
import math
import time
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
from mediapipe import Image, ImageFormat

PAUSE_DURATION = 2.0   #  seconds to freeze after open-hand gesture

#  Landmark IDs
#  Tip and PIP landmarks for each finger
#  Thumb: 4 (tip), 2 (MCP)
#  Index: 8 (tip), 6 (PIP)
#  Middle: 12 (tip), 10 (PIP)
#  Ring:  16 (tip), 14 (PIP)
#  Pinky: 20 (tip), 18 (PIP)
#  Wrist: 0
TIP_IDS  = [4, 8, 12, 16, 20]
PIP_IDS  = [2, 6, 10, 14, 18]   #  for curl detection
WRIST_ID = 0

MODEL_PATH = "hand_landmarker.task"

class HandTracker:
    def __init__(self, detection_con: float = 0.7, tracking_con: float = 0.7):
        base_options = mp_python.BaseOptions(model_asset_path=MODEL_PATH)
        options = mp_vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=1,
            min_hand_detection_confidence=detection_con,
            min_hand_presence_confidence=tracking_con,
            min_tracking_confidence=tracking_con,
            running_mode=mp_vision.RunningMode.VIDEO,
        )
        self.landmarker = mp_vision.HandLandmarker.create_from_options(options)
        self._result    = None
        self.lm_list    = []   #  [(id, px, py), ...]

        #  Exponential Moving Average state for index tip
        self._prev_sx = 0.0
        self._prev_sy = 0.0

        #  Open-hand pause state
        self._paused_until  = 0.0   #  epoch time when pause expires
        self._open_hand_prev = False #  was previous frame also open?

    #  Public API

    def process(self, img_bgr: "np.ndarray", timestamp_ms: int) -> "np.ndarray":
        """Detect + draw in one call.  Returns the annotated frame."""
        rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        mp_img = Image(image_format=ImageFormat.SRGB, data=rgb)
        self._result = self.landmarker.detect_for_video(mp_img, timestamp_ms)
        self.lm_list = []

        if self._result.hand_landmarks and self._result.handedness:
            h, w = img_bgr.shape[:2]
            #  Since the image is flipped (mirrored), MediaPipe sees the user's RIGHT hand as "Left". Filter to only process that hand.
            for hand_idx, handedness in enumerate(self._result.handedness):
                label = handedness[0].category_name   #  "Left" or "Right"
                if label != "Left":                    #  "Left" == user's right hand
                    continue
                lms = self._result.hand_landmarks[hand_idx]
                for i, lm in enumerate(lms):
                    px, py = int(lm.x * w), int(lm.y * h)
                    self.lm_list.append((i, px, py))
                self._draw_hand(img_bgr, lms, w, h)
                break   #  only ever process one hand

        return img_bgr

    def get_gestures(self) -> dict:
        """Return a dict describing the current gesture state."""
        state = {
            "controller_pos":    None,    #  (smoothed_x, smoothed_y) in camera pixels
            "left_click":   False,
            "right_click":  False,
            "pinch":        False,
            "fingers_up":   [],
            "paused":       False,   #  True while open-hand cooldown is active
            "pause_left":   0.0,     #  seconds remaining in pause
        }
        if not self.lm_list:
            return state

        #  Smoothed index finger position
        _, ix, iy = self.lm_list[14] #  Ring finger knuckle
        sx, sy = self._ema(ix, iy)
        state["controller_pos"] = (sx, sy)

        #  Finger‑up detection
        up = self._fingers_up()
        state["fingers_up"] = up

        #  Open-hand pause
        #  Trigger on the RISING edge of all-5-fingers-up to avoid re-triggering
        #  every frame while the hand stays open.
        all_open = len(up) == 5 and all(f == 1 for f in up)
        if all_open and not self._open_hand_prev:
            self._paused_until = time.time() + PAUSE_DURATION
        self._open_hand_prev = all_open

        now = time.time()
        if now < self._paused_until:
            state["paused"]     = True
            state["pause_left"] = round(self._paused_until - now, 1)
            return state   #  suppress all other gestures during cooldown

        if up[3] == 1 or up[4] == 1: #  Make sure ring and pinky are curled otherwise
            return state

        #  Pinch: thumb + index close together
        d_ti = self._dist(4, 8)
        # d_im = self._dist(8, 12)
        # d_tm = self._dist(4, 12)
        # print(d_ti, d_im, d_tm)
        pinch_thr = 65   #  in px, tune if needed
        if d_ti < pinch_thr: #and d_tm < pinch_thr: #and d_im < pinch_thr:
            state["pinch"] = True
            return state   #  pinch takes priority over clicks

        #  Left click: index AND middle curled
        elif len(up) >= 3 and not state["pinch"] and up[1] == 0 and up[2] == 0:
            state["left_click"] = True

        #  Right click: thumb curled
        elif len(up) >= 1 and up[0] == 0:
            state["right_click"] = True

        return state


    def _draw_hand(self, img, lms, w, h):
        """Draw connections and coloured tip circles."""
        CONNECTIONS = [
            (0,1),(1,2),(2,3),(3,4),       # thumb
            (0,5),(5,6),(6,7),(7,8),       # index
            (0,9),(9,10),(10,11),(11,12),  # middle
            (0,13),(13,14),(14,15),(15,16),# ring
            (0,17),(17,18),(18,19),(19,20),# pinky
            (5,9),(9,13),(13,17),          # palm
        ]
        pts = [(int(lm.x*w), int(lm.y*h)) for lm in lms]
        for s, e in CONNECTIONS:
            cv2.line(img, pts[s], pts[e], (80, 80, 80), 1)
        for i, (px, py) in enumerate(pts):
            colour = (0, 255, 100) if i in TIP_IDS else (200, 200, 200)
            cv2.circle(img, (px, py), 5, colour, cv2.FILLED)

    def _fingers_up(self) -> list:
        """Return [thumb, index, middle, ring, pinky] 1=open, 0=curled.
        Fingers 1-4: wrist-distance ratio (robust to rotation).
        Thumb: dedicated lateral check — compares thumb tip distance to index
               MCP (lm 5), which it crosses when curled, vs thumb MCP (lm 2)
               distance to index MCP as a baseline."""
        if len(self.lm_list) < 21:
            return []

        def _d(a_id, b_id):
            _, ax, ay = self.lm_list[a_id]
            _, bx, by = self.lm_list[b_id]
            return math.hypot(ax - bx, ay - by)

        #  Thumb: tip (4) vs MCP (2), both measured to index base (5)
        #  When extended, tip is further from index base than MCP.
        #  When curled inward, tip gets closer to index base than MCP.
        d_tip_to_index_base = _d(4, 5)
        d_mcp_to_index_base = _d(2, 5)
        thumb_up = 1 if d_tip_to_index_base > d_mcp_to_index_base * 0.85 else 0

        #  Fingers 1-4: wrist-to-tip vs wrist-to-PIP distance ratio
        wrist_to_tip = [_d(WRIST_ID, t) for t in TIP_IDS[1:]]
        wrist_to_pip = [_d(WRIST_ID, p) for p in PIP_IDS[1:]]

        up = [thumb_up]
        for i in range(4):
            up.append(1 if wrist_to_tip[i] > wrist_to_pip[i] * 1.2 else 0)
        return up

    def _dist(self, a: int, b: int) -> float:
        _, ax, ay = self.lm_list[a]
        _, bx, by = self.lm_list[b]
        return math.hypot(ax - bx, ay - by)

    def _ema(self, cx: int, cy: int):
        """Dynamic-alpha Exponential Moving Average for smooth cursor tracking."""
        if self._prev_sx == 0 and self._prev_sy == 0:
            self._prev_sx, self._prev_sy = cx, cy
            return cx, cy

        speed = math.hypot(cx - self._prev_sx, cy - self._prev_sy)
        alpha = min(0.15 + (speed / 80.0) * 0.85, 1.0)   # fast → less lag

        sx = self._prev_sx + alpha * (cx - self._prev_sx)
        sy = self._prev_sy + alpha * (cy - self._prev_sy)
        self._prev_sx, self._prev_sy = sx, sy
        return int(sx), int(sy)
