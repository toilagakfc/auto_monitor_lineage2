from PyQt5.QtCore import QObject, pyqtSignal
from services.res_service import ResService


class ResWorker(QObject):
    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, name: str):
        super().__init__()
        self.name = name

    def run(self):
        try:
            ResService.process_res(self.name)
        except Exception as exc:
            self.error.emit(str(exc))
        finally:
            self.finished.emit()
