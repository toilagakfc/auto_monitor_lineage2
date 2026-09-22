import time
import ctypes
from config.static_value import StaticValues
class AutoSender:

    MOUSEEVENTF_LEFTDOWN = 0x0002
    MOUSEEVENTF_LEFTUP = 0x0004

    @staticmethod
    def left_click(x, y):
        try:

            time.sleep(
                StaticValues.delayStep_ms / 1000
            )

            # C#:
            # Cursor.Position = new Point(x, y)

            ctypes.windll.user32.SetCursorPos(
                int(x),
                int(y)
            )

            time.sleep(
                StaticValues.delayStep_ms / 1000
            )

            # C#:
            # mouse_event(2U, ...)

            ctypes.windll.user32.mouse_event(
                AutoSender.MOUSEEVENTF_LEFTDOWN,
                0,
                0,
                0,
                0
            )

            time.sleep(
                StaticValues.delayStep_ms / 1000
            )

            # C#:
            # mouse_event(4U, ...)

            ctypes.windll.user32.mouse_event(
                AutoSender.MOUSEEVENTF_LEFTUP,
                0,
                0,
                0,
                0
            )

        except Exception as e:
            print("LeftClick error:", e)

class POINT(ctypes.Structure):

    _fields_ = [
        ("x", ctypes.c_long),
        ("y", ctypes.c_long)
    ]