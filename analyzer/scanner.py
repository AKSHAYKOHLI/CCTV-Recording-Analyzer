from pathlib import Path

from analyzer.path_parser import parse_recording_path
from utils.logger import logger


class RecordingScanner:

    def __init__(self, root_path):

        self.root_path = Path(root_path)

    def scan(self):

        recordings = []

        if not self.root_path.exists():

            logger.error(
                f"Recording directory not found: {self.root_path}"
            )

            raise FileNotFoundError(
                f"Directory not found: {self.root_path}"
            )

        try:

            date_folders = sorted(
                self.root_path.iterdir(),
                key=lambda folder: folder.name
            )

        except PermissionError:

            logger.exception(
                f"Permission denied: {self.root_path}"
            )

            return recordings

        except OSError:

            logger.exception(
                f"Unable to access recording directory: {self.root_path}"
            )

            return recordings

        for date_folder in date_folders:

            if not date_folder.is_dir():
                continue

            try:

                camera_folders = sorted(
                    date_folder.iterdir(),
                    key=lambda folder: int(folder.name)
                )

            except PermissionError:

                logger.warning(
                    f"Skipping inaccessible date folder: {date_folder}"
                )

                continue

            except OSError:

                logger.warning(
                    f"Unable to access date folder: {date_folder}"
                )

                continue

            for camera_folder in camera_folders:

                if not camera_folder.is_dir():
                    continue

                try:

                    mp4_files = sorted(
                        camera_folder.glob("*.mp4"),
                        key=lambda file: file.name
                    )

                except PermissionError:

                    logger.warning(
                        f"Skipping inaccessible camera folder: {camera_folder}"
                    )

                    continue

                except OSError:

                    logger.warning(
                        f"Unable to access camera folder: {camera_folder}"
                    )

                    continue

                for mp4_file in mp4_files:

                    try:

                        recordings.append(

                            parse_recording_path(
                                mp4_file
                            )

                        )

                    except Exception:

                        logger.exception(
                            f"Failed to parse recording path: {mp4_file}"
                        )

                        continue

        return recordings