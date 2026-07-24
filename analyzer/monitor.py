from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from analyzer.path_parser import parse_recording_path
from utils.logger import logger

class RecordingMonitor(FileSystemEventHandler):

    def __init__(self, callback):

        super().__init__()

        self.callback = callback

    def on_created(self, event):

        if (
            not event.is_directory
            and event.src_path.lower().endswith(".mp4")
        ):

            recording = parse_recording_path(
                event.src_path
            )

            self.callback(
                recording
            )


class FolderMonitor:

    def __init__(self, folder, callback):

        self.folder = folder

        self.callback = callback

        self.observer = Observer()

    def start(self):

        handler = RecordingMonitor(
            self.callback
        )

        self.observer.schedule(
            handler,
            self.folder,
            recursive=True
        )

        self.observer.start()

        logger.info("Folder monitoring started.")

    def stop(self):

        self.observer.stop()

        self.observer.join()

        logger.info("Folder monitoring stopped.")