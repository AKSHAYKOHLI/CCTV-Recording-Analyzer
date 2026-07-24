from pathlib import Path
from datetime import datetime


def parse_recording_path(file_path):

    file_path = Path(file_path)

    camera_folder = file_path.parent

    date_folder = camera_folder.parent

    return {

        "date": datetime.strptime(
            date_folder.name,
            "%d-%m-%Y"
        ).date(),

        "camera": camera_folder.name,

        "file_name": file_path.name,

        "full_path": str(file_path)

    }