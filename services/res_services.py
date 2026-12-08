import win32gui
import win32process
import win32con
import time
import pyautogui


class ResService:
    def __init__(self, hwnd, width=1280, height=720, pid=None):
        self.hwnd = hwnd
        self.width = width
        self.height = height
        self.pid = pid

    def rescue_window(self):
        if not win32gui.IsWindow(self.hwnd):
            raise ValueError(f"Invalid game window handle: {self.hwnd}")
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Configured game window width and height must be positive.")
        if self.pid is not None:
            _, window_pid = win32process.GetWindowThreadProcessId(self.hwnd)
            if window_pid != self.pid:
                raise ValueError(
                    f"Window {self.hwnd} no longer belongs to process {self.pid}."
                )

        win32gui.ShowWindow(self.hwnd, win32con.SW_RESTORE)
        left, top, right, bottom = win32gui.GetWindowRect(self.hwnd)
        width = right - left
        height = bottom - top

        if (width, height) != (self.width, self.height):
            win32gui.SetWindowPos(
                self.hwnd,
                0,
                left,
                top,
                self.width,
                self.height,
                win32con.SWP_NOZORDER | win32con.SWP_NOACTIVATE
            )

        win32gui.SetForegroundWindow(self.hwnd)
        time.sleep(0.2)
        if win32gui.GetForegroundWindow() != self.hwnd:
            raise RuntimeError(f"Could not activate game window: {self.hwnd}")

        left, top, right, bottom = win32gui.GetWindowRect(self.hwnd)
        width = right - left
        height = bottom - top
        if (width, height) != (self.width, self.height):
            raise RuntimeError(
                f"Could not resize game window to {self.width}x{self.height}."
            )

        pyautogui.moveTo(
            left + width // 2 - 50,
            top + height // 2 + 60
        )
        pyautogui.mouseDown(button="left")
        try:
            time.sleep(0.05)
        finally:
            pyautogui.mouseUp(button="left")

        return True


if __name__ == '__main__':
    res = ResService(200490)
    res.rescue_window()