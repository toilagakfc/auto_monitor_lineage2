import threading
from dataclasses import dataclass

from PyQt5.QtCore import QObject, pyqtSignal

from services.res_services import ResService


@dataclass(frozen=True)
class MonitoredProcess:
    row_index: int
    name: str
    pid: int
    hwnd: int


class AutoResurrectionController(QObject):
    log_message = pyqtSignal(str)
    active_changed = pyqtSignal(bool)

    def __init__(
        self,
        width,
        height,
        retry_delay=5.0,
        service_factory=ResService
    ):
        super().__init__()
        self._width = width
        self._height = height
        self._retry_delay = retry_delay
        self._service_factory = service_factory
        self._condition = threading.Condition()
        self._targets = {}
        self._hp_values = {}
        self._enabled_targets = set()
        self._active = False
        self._closed = False
        self._thread = threading.Thread(
            target=self._run,
            name="auto-resurrection",
            daemon=True
        )
        self._thread.start()

    def register_target(self, row_index, name, pid, hwnd):
        if pid <= 0 or hwnd <= 0:
            raise ValueError("A monitored process must have a valid PID and HWND.")

        target = MonitoredProcess(row_index, name, pid, hwnd)
        with self._condition:
            if self._closed:
                return
            if self._targets.get(row_index) != target:
                self._hp_values[row_index] = None
            self._targets[row_index] = target
            self._condition.notify_all()

    def unregister_target(self, row_index):
        became_inactive = False
        with self._condition:
            self._targets.pop(row_index, None)
            self._hp_values.pop(row_index, None)
            self._enabled_targets.discard(row_index)
            if not self._enabled_targets and self._active:
                self._active = False
                became_inactive = True
            self._condition.notify_all()

        if became_inactive:
            self.active_changed.emit(False)

    def update_hp(self, row_index, hp_value):
        with self._condition:
            if row_index in self._targets:
                self._hp_values[row_index] = hp_value
                self._condition.notify_all()

    def start(self):
        became_active = False
        became_inactive = False
        with self._condition:
            if self._closed:
                return 0
            self._enabled_targets = set(self._targets)
            if not self._enabled_targets:
                became_inactive = self._active
                self._active = False
                self._condition.notify_all()
                target_count = 0
            else:
                became_active = not self._active
                self._active = True
                target_count = len(self._enabled_targets)
                self._condition.notify_all()

        if became_inactive:
            self.active_changed.emit(False)
        if not target_count:
            return 0
        if became_active:
            self.active_changed.emit(True)
        self.log_message.emit(
            f"Auto resurrection enabled for {target_count} monitored process(es)."
        )
        return target_count

    def stop(self):
        with self._condition:
            was_active = self._active
            self._active = False
            self._enabled_targets.clear()
            self._condition.notify_all()

        if was_active:
            self.active_changed.emit(False)
            self.log_message.emit("Auto resurrection stopped.")
        return was_active

    def close(self):
        with self._condition:
            self._closed = True
            self._active = False
            self._enabled_targets.clear()
            self._condition.notify_all()

        if self._thread.is_alive():
            self._thread.join(timeout=2)

    def _next_dead_target(self):
        for row_index, target in self._targets.items():
            if (
                row_index in self._enabled_targets
                and self._hp_values.get(row_index) == 0
            ):
                return target
        return None

    def _run(self):
        while True:
            with self._condition:
                self._condition.wait_for(
                    lambda: self._closed
                    or (
                        self._active
                        and self._next_dead_target() is not None
                    )
                )
                if self._closed:
                    return
                target = self._next_dead_target()

            if target is None:
                continue

            with self._condition:
                if (
                    self._closed
                    or not self._active
                    or target.row_index not in self._enabled_targets
                    or self._hp_values.get(target.row_index) != 0
                ):
                    continue

            try:
                self._service_factory(
                    target.hwnd,
                    self._width,
                    self._height,
                    target.pid
                ).rescue_window()
                self.log_message.emit(
                    f"Auto resurrection click sent for {target.name}."
                )
            except Exception as exc:
                self.log_message.emit(
                    f"Auto resurrection failed for {target.name}: {exc}"
                )

            with self._condition:
                self._condition.wait_for(
                    lambda: self._closed
                    or not self._active
                    or target.row_index not in self._enabled_targets
                    or self._hp_values.get(target.row_index) != 0,
                    timeout=self._retry_delay
                )
