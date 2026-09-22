import win32gui
import win32con
import time
import pyautogui
class ResService:
    def __init__(self,hwnd):
        self.hwnd = hwnd
                
    def rescue_window(self):
        if not win32gui.IsWindow(self.hwnd):
            return

        # Lấy title
        title = win32gui.GetWindowText(self.hwnd)
        # Lấy Window Rect
        left, top, right, bottom = win32gui.GetWindowRect(self.hwnd)
        width = right - left
        height = bottom - top

        # Center của window
        center_x = left + width // 2
        center_y = top + height // 2 + height // 27

        # ========================================================
        # Click center
        # ========================================================

        try:
            # Activate window
            win32gui.ShowWindow(
                self.hwnd,
                win32con.SW_RESTORE
            )

            win32gui.SetForegroundWindow(self.hwnd)
            
            time.sleep(2)

            pyautogui.click(
                center_x,
                center_y
            )

        except Exception as e:
            print("Click error:", e)


if __name__ == '__main__':
    res = ResService(200490)
    res.rescue_window()