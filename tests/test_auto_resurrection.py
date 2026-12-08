import queue
import unittest

from services.auto_resurrection import AutoResurrectionController


class AutoResurrectionControllerTests(unittest.TestCase):
    def test_handles_dead_processes_sequentially_until_each_recovers(self):
        attempts = queue.Queue()

        class FakeResService:
            def __init__(self, hwnd, width, height, pid):
                self.args = (hwnd, width, height, pid)

            def rescue_window(self):
                attempts.put(self.args)

        controller = AutoResurrectionController(
            width=1280,
            height=720,
            retry_delay=0.2,
            service_factory=FakeResService
        )
        try:
            controller.register_target(0, "A", 201, 101)
            controller.register_target(1, "B", 202, 102)
            controller.update_hp(0, 0)
            controller.update_hp(1, 0)

            self.assertEqual(controller.start(), 2)
            self.assertEqual(attempts.get(timeout=1), (101, 1280, 720, 201))
            with self.assertRaises(queue.Empty):
                attempts.get(timeout=0.05)

            controller.update_hp(0, 100)
            self.assertEqual(attempts.get(timeout=1), (102, 1280, 720, 202))

            self.assertTrue(controller.stop())
        finally:
            controller.close()

    def test_start_only_includes_processes_monitored_when_command_arrives(self):
        attempts = queue.Queue()

        class FakeResService:
            def __init__(self, hwnd, width, height, pid):
                self.args = (hwnd, width, height, pid)

            def rescue_window(self):
                attempts.put(self.args)

        controller = AutoResurrectionController(
            width=1280,
            height=720,
            retry_delay=0.2,
            service_factory=FakeResService
        )
        try:
            controller.register_target(0, "A", 201, 101)
            controller.update_hp(0, 0)
            self.assertEqual(controller.start(), 1)

            controller.register_target(1, "B", 202, 102)
            controller.update_hp(1, 0)
            self.assertEqual(attempts.get(timeout=1), (101, 1280, 720, 201))
            with self.assertRaises(queue.Empty):
                attempts.get(timeout=0.05)

            self.assertTrue(controller.stop())
        finally:
            controller.close()

    def test_start_returns_zero_when_no_processes_are_registered(self):
        controller = AutoResurrectionController(
            width=1280,
            height=720,
            service_factory=lambda *args: None
        )
        try:
            self.assertEqual(controller.start(), 0)
        finally:
            controller.close()

    def test_active_signal_tracks_start_stop_and_last_process_removal(self):
        controller = AutoResurrectionController(
            width=1280,
            height=720,
            service_factory=lambda *args: None
        )
        states = []
        controller.active_changed.connect(states.append)
        try:
            controller.register_target(0, "A", 201, 101)
            self.assertEqual(controller.start(), 1)
            self.assertEqual(states, [True])

            controller.unregister_target(0)
            self.assertEqual(states, [True, False])
            self.assertFalse(controller.stop())
        finally:
            controller.close()


if __name__ == "__main__":
    unittest.main()
