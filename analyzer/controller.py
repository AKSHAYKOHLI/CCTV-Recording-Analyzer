import threading


class AnalysisController:

    def __init__(self):

        self.paused = False

        self.stopped = False

        self.pause_event = threading.Event()

        self.pause_event.set()

    def pause(self):

        self.paused = True

        self.pause_event.clear()

    def resume(self):

        self.paused = False

        self.pause_event.set()

    def stop(self):

        self.stopped = True

        self.pause_event.set()

    def check_state(self):

        self.pause_event.wait()

        return not self.stopped