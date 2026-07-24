from pathlib import Path
from datetime import datetime, timedelta
import subprocess


# ==================================================
# Configuration
# ==================================================

ROOT_FOLDER = Path("Test_10_Recordings")

DATES = [
    "01-06-2026",
    "02-06-2026"
]

CAMERAS = [
    "1",
    "2",
    "3",
    "4",
    "5"
]

RECORDINGS_PER_CAMERA = 5

CLIP_DURATION = 10

CREATE_GAPS = True


# ==================================================
# Generate Recordings
# ==================================================

for date_string in DATES:

    date_folder = ROOT_FOLDER / date_string

    date_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    start_time = datetime.strptime(
        f"{date_string} 00:00:00",
        "%d-%m-%Y %H:%M:%S"
    )

    for camera in CAMERAS:

        camera_folder = date_folder / camera

        camera_folder.mkdir(
            exist_ok=True
        )

        current_time = start_time

        for recording in range(
            RECORDINGS_PER_CAMERA
        ):

            if (
                CREATE_GAPS
                and recording == 12
            ):

                current_time += timedelta(
                    seconds=30
                )

            filename = (
                current_time.strftime(
                    "%Y-%m-%d_%H-%M-%S"
                )
                + ".mp4"
            )

            output_file = (
                camera_folder / filename
            )

            command = [

                "ffmpeg",

                "-y",

                "-f",
                "lavfi",

                "-i",
                f"color=c=black:s=640x480:d={CLIP_DURATION}",

                "-c:v",
                "libx264",

                str(output_file)

            ]

            subprocess.run(
                command,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True
            )

            current_time += timedelta(
                seconds=CLIP_DURATION
            )

print()

print("Dataset generated successfully!")

print(f"Location : {ROOT_FOLDER.resolve()}")