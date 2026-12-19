"""Background telemetry polling."""
from PyQt5.QtCore import QThread, pyqtSignal
from .telemetry import collect
import time

class MonitorWorker(QThread):
    updated = pyqtSignal(dict)
    def __init__(self, interval=1.0, parent=None):
        super().__init__(parent); self.interval = interval; self._stop = False
    def run(self):
        previous = None; stamp = time.monotonic()
        while not self._stop:
            now = time.monotonic(); data = collect(previous, now-stamp)
            self.updated.emit(data)
            previous = (data['network']['received_bytes'], data['network']['transmitted_bytes']); stamp = now
            self.msleep(int(self.interval*1000))
    def stop(self):
        self._stop = True; self.wait(3000)
