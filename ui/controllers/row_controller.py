import threading


class RowController:

    def __init__(self, bot_model, log_callback):
        self.bot_model = bot_model
        self.log = log_callback

        self.row_threads = {}
        self.stop_events = {}

    def start_monitoring(self, row_index, pid, name):

        if (row_index in self.row_threads and self.row_threads[row_index].is_alive()):
            return

        stop_event = threading.Event()
        self.stop_events[row_index] = stop_event

        thread = threading.Thread(
            target=self._run_monitor,
            args=(row_index, pid, name, stop_event),
            daemon=True,
            name=f"hp-monitor-{row_index}"
        )

        self.row_threads[row_index] = thread
        thread.start()

        self.log(
            f"Đã kích hoạt luồng quét HP cho Hàng {row_index}"
        )
        self.bot_model.row_monitor_started.emit(row_index)

    def stop_monitoring(self, row_index):

        if row_index not in self.stop_events:
            return

        self.stop_events[row_index].set()

        thread = self.row_threads.get(row_index)

        if thread:
            thread.join(timeout=1)
            self.row_threads.pop(row_index, None)

        self.stop_events.pop(row_index, None)

        self.log(
            f"Đã dừng luồng quét HP của Hàng {row_index}"
        )

    def _run_monitor(self, row_index, pid, name, stop_event):

        try:
            self.bot_model.monitor_process(
                row_index,
                pid,
                name,
                stop_event
            )

        except Exception as exc:
            self.log(
                f"Lỗi monitor Hàng {row_index}: {exc}"
            )

            self.bot_model.row_monitor_error.emit(
                row_index,
                str(exc)
            )

        finally:
            self.bot_model.row_monitor_stopped.emit(
                row_index
            )