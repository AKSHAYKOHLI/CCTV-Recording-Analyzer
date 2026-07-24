from datetime import timedelta
from utils.logger import logger

class GapDetector:

    @staticmethod
    def detect(recordings):

        recordings.sort(
            key=lambda recording: (
                recording["camera"],
                recording["start_time"]
            )
        )

        gaps = []

        cameras = {}

        for recording in recordings:
            camera = recording["camera"]

            cameras.setdefault(camera, []).append(recording)

        for camera, camera_recordings in cameras.items():

            for i in range(len(camera_recordings) - 1):

                current = camera_recordings[i]
                next_recording = camera_recordings[i + 1]

                if next_recording["start_time"] > current["end_time"]:

                    gap = next_recording["start_time"] - current["end_time"]

                    gap_info = {
                        "camera": camera,
                        "gap_start": current["end_time"],
                        "gap_end": next_recording["start_time"],
                        "gap_duration": gap
                    }

                    gaps.append(gap_info)

                    logger.warning(
                        f"Gap detected | "
                        f"Camera: {camera} | "
                        f"Start: {gap_info['gap_start']} | "
                        f"End: {gap_info['gap_end']} | "
                        f"Duration: {int(gap.total_seconds())} seconds"
                    )

        return gaps