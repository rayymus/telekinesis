import pyautogui
import ApplicationServices
import AppKit

pyautogui.PAUSE = 0
pyautogui.FAILSAFE = False

class MouseController:
    def __init__(self, screen_w, screen_h):
        self.screen_w = screen_w
        self.screen_h = screen_h
        
        #  State tracking
        self.prev_left_click = False
        self.prev_right_click = False
        self.prev_pinch = False
        
        # Window dragging state
        self.dragged_window = None
        self.drag_start_app_pos = None
        self.drag_start_cursor_pos = None

    def map_coordinates(self, cam_x, cam_y, cam_w, cam_h):
        #  Define a smaller active box in the center of the camera 
        active_margin_x = 100
        active_margin_y = 100
        
        active_w = cam_w - 2 * active_margin_x
        active_h = cam_h - 2 * active_margin_y
        
        if active_w <= 0 or active_h <= 0:
            return 0, 0
            
        screen_x = (cam_x - active_margin_x) * self.screen_w / active_w
        screen_y = (cam_y - active_margin_y) * self.screen_h / active_h
        
        #  Clamp to screen bounds
        screen_x = max(0, min(self.screen_w, screen_x))
        screen_y = max(0, min(self.screen_h, screen_y))
        
        return int(screen_x), int(screen_y)

    def process_state(self, state, cam_w, cam_h):
        if state["controller_pos"] is None or state.get("paused"):
            return
            
        cam_x, cam_y = state["controller_pos"]
        screen_x, screen_y = self.map_coordinates(cam_x, cam_y, cam_w, cam_h)
        
        #  Window Dragging (Pinch)
        if state["pinch"]:
            if not self.prev_pinch:
                #  Started pinching
                err, win, pos = self.get_front_window_ax()
                if not err and win and pos:
                    self.dragged_window = win
                    self.drag_start_app_pos = pos
                    self.drag_start_cursor_pos = (cam_x, cam_y)
            else:
                #  Smoothly move the window without touching cursor
                if getattr(self, "dragged_window", None) and self.drag_start_app_pos:
                    dx = (cam_x - self.drag_start_cursor_pos[0]) * (self.screen_w / cam_w) * 1.5
                    dy = (cam_y - self.drag_start_cursor_pos[1]) * (self.screen_h / cam_h) * 1.5
                    
                    new_x = self.drag_start_app_pos[0] + dx
                    new_y = self.drag_start_app_pos[1] + dy
                    self.set_window_pos_ax(self.dragged_window, new_x, new_y)
        else:
            #  Stopped pinching
            self.dragged_window = None
            self.drag_start_app_pos = None
            self.drag_start_cursor_pos = None
            
            #  Move cursor normally if NOT pinching
            try:
                pyautogui.moveTo(screen_x, screen_y)
            except Exception:
                pass

        self.prev_pinch = state["pinch"]

        #  Left Click (Curl Index & Middle)
        if state["left_click"] and not self.prev_left_click:
            pyautogui.click(button="left")
        self.prev_left_click = state["left_click"]

        #  Right Click (Curl Thumb)
        if state["right_click"] and not self.prev_right_click:
            pyautogui.click(button="right")
        self.prev_right_click = state["right_click"]

    def get_front_window_ax(self):
        try:
            workspace = AppKit.NSWorkspace.sharedWorkspace()
            active_app = workspace.frontmostApplication()
            pid = active_app.processIdentifier()
            
            app_element = ApplicationServices.AXUIElementCreateApplication(pid)
            err, focused_window = ApplicationServices.AXUIElementCopyAttributeValue(
                app_element, ApplicationServices.kAXFocusedWindowAttribute, None
            )
            
            if err == 0 and focused_window:
                err, pos_val = ApplicationServices.AXUIElementCopyAttributeValue(
                    focused_window, ApplicationServices.kAXPositionAttribute, None
                )
                if err == 0:
                    success, point = ApplicationServices.AXValueGetValue(
                        pos_val, ApplicationServices.kAXValueCGPointType, None
                    )
                    if success:
                        return False, focused_window, (point.x, point.y)
        except Exception as e:
            pass
        return True, None, None

    def set_window_pos_ax(self, window, x, y):
        try:
            new_point = ApplicationServices.CGPoint(x, y)
            new_pos_val = ApplicationServices.AXValueCreate(
                ApplicationServices.kAXValueCGPointType, new_point
            )
            ApplicationServices.AXUIElementSetAttributeValue(
                window, ApplicationServices.kAXPositionAttribute, new_pos_val
            )
        except Exception:
            pass
