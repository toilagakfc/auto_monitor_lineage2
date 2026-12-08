from contextlib import ExitStack
import unittest
from unittest.mock import patch

import win32con

from services.res_services import ResService


class ResServiceTests(unittest.TestCase):
    def test_keeps_matching_size_and_clicks_at_configured_offset(self):
        hwnd = 42
        rect = (100, 200, 1380, 920)

        with ExitStack() as stack:
            stack.enter_context(
                patch("services.res_services.win32gui.IsWindow", return_value=True)
            )
            stack.enter_context(
                patch("services.res_services.win32gui.GetWindowRect", return_value=rect)
            )
            stack.enter_context(patch("services.res_services.win32gui.ShowWindow"))
            stack.enter_context(
                patch("services.res_services.win32gui.SetForegroundWindow")
            )
            stack.enter_context(
                patch(
                    "services.res_services.win32gui.GetForegroundWindow",
                    return_value=hwnd,
                )
            )
            set_window_pos = stack.enter_context(
                patch("services.res_services.win32gui.SetWindowPos")
            )
            move_to = stack.enter_context(
                patch("services.res_services.pyautogui.moveTo")
            )
            mouse_down = stack.enter_context(
                patch("services.res_services.pyautogui.mouseDown")
            )
            mouse_up = stack.enter_context(
                patch("services.res_services.pyautogui.mouseUp")
            )
            sleep = stack.enter_context(patch("services.res_services.time.sleep"))
            result = ResService(hwnd, 1280, 720).rescue_window()

        self.assertTrue(result)
        set_window_pos.assert_not_called()
        move_to.assert_called_once_with(690, 620)
        mouse_down.assert_called_once_with(button="left")
        mouse_up.assert_called_once_with(button="left")
        sleep.assert_any_call(0.05)

    def test_resizes_before_clicking(self):
        hwnd = 42
        original_rect = (10, 20, 1010, 620)
        resized_rect = (10, 20, 1290, 740)

        with ExitStack() as stack:
            stack.enter_context(
                patch("services.res_services.win32gui.IsWindow", return_value=True)
            )
            stack.enter_context(
                patch(
                    "services.res_services.win32gui.GetWindowRect",
                    side_effect=[original_rect, resized_rect],
                )
            )
            stack.enter_context(patch("services.res_services.win32gui.ShowWindow"))
            stack.enter_context(
                patch("services.res_services.win32gui.SetForegroundWindow")
            )
            stack.enter_context(
                patch(
                    "services.res_services.win32gui.GetForegroundWindow",
                    return_value=hwnd,
                )
            )
            set_window_pos = stack.enter_context(
                patch("services.res_services.win32gui.SetWindowPos")
            )
            move_to = stack.enter_context(
                patch("services.res_services.pyautogui.moveTo")
            )
            mouse_down = stack.enter_context(
                patch("services.res_services.pyautogui.mouseDown")
            )
            mouse_up = stack.enter_context(
                patch("services.res_services.pyautogui.mouseUp")
            )
            sleep = stack.enter_context(patch("services.res_services.time.sleep"))
            ResService(hwnd, 1280, 720).rescue_window()

        set_window_pos.assert_called_once_with(
            hwnd,
            0,
            10,
            20,
            1280,
            720,
            win32con.SWP_NOZORDER | win32con.SWP_NOACTIVATE,
        )
        move_to.assert_called_once_with(600, 440)
        mouse_down.assert_called_once_with(button="left")
        mouse_up.assert_called_once_with(button="left")
        sleep.assert_any_call(0.05)

    def test_rejects_invalid_window_handle(self):
        with ExitStack() as stack:
            stack.enter_context(
                patch("services.res_services.win32gui.IsWindow", return_value=False)
            )
            move_to = stack.enter_context(
                patch("services.res_services.pyautogui.moveTo")
            )
            with self.assertRaisesRegex(ValueError, "Invalid game window handle"):
                ResService(42).rescue_window()

        move_to.assert_not_called()

    def test_rejects_window_reused_by_another_process(self):
        with ExitStack() as stack:
            stack.enter_context(
                patch("services.res_services.win32gui.IsWindow", return_value=True)
            )
            process_lookup = stack.enter_context(
                patch(
                    "services.res_services.win32process.GetWindowThreadProcessId",
                    return_value=(1, 999),
                )
            )
            move_to = stack.enter_context(
                patch("services.res_services.pyautogui.moveTo")
            )
            with self.assertRaisesRegex(ValueError, "no longer belongs"):
                ResService(42, pid=654).rescue_window()

        process_lookup.assert_called_once_with(42)
        move_to.assert_not_called()


if __name__ == "__main__":
    unittest.main()
