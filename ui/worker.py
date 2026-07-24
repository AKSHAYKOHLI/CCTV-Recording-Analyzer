from PyQt6.QtCore import QObject
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtCore import pyqtSlot
from PyQt6.QtCore import QThread
from analyzer.analysis import run_analysis


class AnalysisWorker(QObject):

    finished = pyqtSignal(dict)

    error = pyqtSignal(str)

    progress = pyqtSignal(int, dict)

    new_recording = pyqtSignal(dict)

    def __init__(
        self,
        controller,
        folder
    ):

        super().__init__()

        self.controller = controller

        self.folder = folder

    @pyqtSlot()
    def run(self):

        try:

            results = run_analysis(
                self.folder,
                controller=self.controller,
                progress_callback=self.send_progress
            )

            self.finished.emit(results)

        except Exception as e:

            self.error.emit(str(e))

    def send_progress(
        self,
        progress,
        recording
    ):

        self.progress.emit(
            progress,
            recording
        )

    def pause(self):

        self.controller.pause()


    def resume(self):

        self.controller.resume()


    def stop(self):

        self.controller.stop()