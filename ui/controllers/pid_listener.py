import win32gui
import win32process
import mouse
import keyboard


class PIDListener:

    def __init__(self, log_callback):
        self.log = log_callback

    def find_window_pid(self):

        if keyboard.is_pressed("ESC"):
            return None

        if not mouse.is_pressed(button="right"):
            return None

        x, y = win32gui.GetCursorPos()

        hwnd = win32gui.WindowFromPoint((x, y))
        hwnd = win32gui.GetAncestor(hwnd, 2)

        if not hwnd:
            return None

        _, pid = win32process.GetWindowThreadProcessId(hwnd)

        window_title = win32gui.GetWindowText(hwnd)

        self.log(
            f"Window Name {window_title}, hWnd: {hwnd}, ProcessID: {pid}"
        )

        return hwnd,pid