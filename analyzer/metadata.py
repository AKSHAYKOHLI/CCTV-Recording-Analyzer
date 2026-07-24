import json
import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime, timedelta

class ZeroByteFileError(RuntimeError):
    pass

class MetadataExtractor:

    @staticmethod
    def extract(file_path):

        file_path = Path(file_path)

        if file_path.stat().st_size == 0:

            raise ZeroByteFileError(
                f"{file_path.name} is a zero-byte file."
            )

        if getattr(sys, "frozen", False):

            base_path = Path(sys._MEIPASS)

        else:

            base_path = Path(__file__).resolve().parent.parent

        ffprobe_path = (
            base_path
            / "ffmpeg"
            / "ffprobe.exe"
        )

        if getattr(sys, "frozen", False):

            if not ffprobe_path.exists():

                raise RuntimeError(
                    "Bundled ffprobe.exe not found."
                )

            ffprobe = str(ffprobe_path)

        else:

            if ffprobe_path.exists():

                ffprobe = str(ffprobe_path)

            else:

                ffprobe = "ffprobe"

        command = [

            ffprobe,

            "-v", "error",

            "-print_format", "json",

            "-show_format",

            "-show_streams",

            str(file_path)

        ]

        creation_flags = 0

        if os.name == "nt":

            creation_flags = subprocess.CREATE_NO_WINDOW

        result = subprocess.run(

            command,

            capture_output=True,

            text=True,

            creationflags=creation_flags

        )

        if result.returncode != 0:

            error_message = result.stderr.strip()

            if not error_message:

                error_message = "No error message returned by ffprobe."

            raise RuntimeError(

                f"Unable to read metadata for {file_path.name}\n"
                f"ffprobe error: {error_message}"

            )

        try:

            metadata = json.loads(result.stdout)

        except json.JSONDecodeError as e:

            raise RuntimeError(

                f"Invalid JSON returned by ffprobe "
                f"for {file_path.name}: {e}"

            )

        if "format" not in metadata:

            raise RuntimeError(

                f"No format information found "
                f"for {file_path.name}"

            )

        format_info = metadata["format"]

        video_stream = {}

        for stream in metadata.get("streams", []):

            if stream.get("codec_type") == "video":

                video_stream = stream

                break

        try:
            duration = float(format_info["duration"])
            file_size = int(format_info["size"])
        except KeyError as e:
            raise RuntimeError(
                f"Missing metadata field '{e.args[0]}' in {file_path.name}"
            )

        codec = video_stream.get(
            "codec_name",
            "Unknown"
        )

        width = video_stream.get("width")

        height = video_stream.get("height")

        if width and height:

            resolution = f"{width}x{height}"

        else:

            resolution = "Unknown"

        fps = 0.0

        frame_rate = video_stream.get(
            "avg_frame_rate",
            "0/1"
        )

        try:

            numerator, denominator = frame_rate.split("/")

            denominator = float(denominator)

            if denominator != 0:

                fps = round(
                    float(numerator) / denominator,
                    2
                )

        except Exception:

            pass

        bitrate = int(

            video_stream.get(

                "bit_rate",

                format_info.get(
                    "bit_rate",
                    0
                )

            )

        )

        try:
            start_time = datetime.strptime(
                file_path.stem,
                "%Y-%m-%d_%H-%M-%S"
            )
        except ValueError:
            raise RuntimeError(
                f"Invalid filename format: {file_path.name}"
            )

        end_time = start_time + timedelta(

            seconds=duration

        )

        return {

            "file_name": file_path.name,

            "full_path": str(file_path),

            "file_size": file_size,

            "duration": duration,

            "start_time": start_time,

            "end_time": end_time,

            "codec": codec,

            "resolution": resolution,

            "fps": fps,

            "bitrate": bitrate

        }