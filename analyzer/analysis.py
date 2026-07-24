from analyzer.scanner import RecordingScanner
from analyzer.metadata import MetadataExtractor, ZeroByteFileError
from analyzer.gap_detector import GapDetector
from analyzer.statistics import StatisticsCalculator
from analyzer.database import DatabaseManager
from config.database import get_database
from utils.logger import logger
from analyzer.analytics import AnalyticsEngine

def process_recording(
    recording,
    db
):

    if db.recording_exists(
        recording["full_path"]
    ):

        return None

    try:

        metadata = MetadataExtractor.extract(
            recording["full_path"]
        )

    except ZeroByteFileError as e:

        logger.warning(
            f"Skipping invalid recording: "
            f"{recording['file_name']}"
        )

        logger.warning(str(e))

        return None, "zero_byte"

    except (ValueError, RuntimeError) as e:

        logger.warning(
            f"Skipping invalid recording: "
            f"{recording['file_name']}"
        )

        logger.warning(str(e))

        return None, "metadata_error"

    metadata["camera"] = recording["camera"]

    metadata["date"] = recording["date"]

    db.insert_recording(
        metadata
    )

    return metadata, "processed"

def run_live_analysis(recording):

    db = get_database()

    try:

        metadata, status = process_recording(
            recording,
            db
        )

        if status == "processed":

            db.commit()

        return metadata 
    

    finally:

        db.close()

def run_analysis(
    root_folder,
    controller=None,
    progress_callback=None
):
    logger.info(
        "Analysis started."
    )

    db = get_database()

    try:

        scanner = RecordingScanner(root_folder)

        recordings = scanner.scan()

        files_to_process = []

        for recording in recordings:

            if not db.recording_exists(
                recording["full_path"]
            ):

                files_to_process.append(
                    recording
                )

        total_files = len(files_to_process)

        already_processed = (
            len(recordings)
            - total_files
        )

        if already_processed > 0:

            logger.info(

                f"Resume detected: "
                f"{already_processed} recording(s) "
                f"already processed."

            )

        #
        # -----------------------------------------
        # No new recordings
        # -----------------------------------------
        #

        if total_files == 0:

            analytics_recordings = db.get_recordings_for_analytics()

            duration_recordings = (
                db.get_recordings_for_duration_consistency()
            )

            configuration_groups = AnalyticsEngine.group_by_configuration(
                analytics_recordings
            )

            configuration_statistics = (
                AnalyticsEngine.calculate_camera_statistics(
                    configuration_groups
                )
            )

            size_anomalies = (
                AnalyticsEngine.detect_size_anomalies(
                    configuration_statistics
                )
            )

            gap_statistics = AnalyticsEngine.calculate_gap_statistics(
                db
            )

            camera_health = (
                AnalyticsEngine.calculate_camera_health(
                    configuration_statistics,
                    gap_statistics,
                    size_anomalies
                )
            )

            motion_activity = (
                AnalyticsEngine.calculate_motion_activity(
                    size_anomalies
                )
            )

            camera_utilization = (
                AnalyticsEngine.calculate_camera_utilization(
                    configuration_statistics,
                    motion_activity
                )
            )

            duration_consistency = (
                AnalyticsEngine.calculate_duration_consistency(
                    duration_recordings
                )
            )

            date_stats = db.get_date_statistics()

            storage_forecast = (
                AnalyticsEngine.calculate_storage_forecast(
                    date_stats
                )
            )

            logger.info(
                "No new recordings found."
            )

            return {

                "metadata": [],

                "gaps": [],

                "camera_stats": {},

                "date_stats": {},

                "size_anomalies": size_anomalies,

                "gap_statistics": gap_statistics,

                "camera_health": camera_health,

                "motion_activity": motion_activity,

                "storage_forecast": storage_forecast,  

                "camera_utilization": camera_utilization,

                "duration_consistency": duration_consistency,

                "total_files_found": len(recordings),

                "files_processed": 0,

                "already_processed": already_processed,

                "zero_byte_files": 0,

                "metadata_errors": 0,

                "message": "No new recordings found."

            }

        #
        # -----------------------------------------
        # Process new recordings
        # -----------------------------------------
        #

        metadata_list = []

        logged_progress = set()

        processed_count = 0

        zero_byte_skipped = 0

        metadata_error_skipped = 0

        for index, recording in enumerate(
            files_to_process,
            start=1
        ):

            if controller and not controller.check_state():

                break

            progress = int(
                (index / total_files) * 100
            )

            for milestone in (
                25,
                50,
                75,
                100
            ):

                if (
                    progress >= milestone
                    and milestone not in logged_progress
                ):

                    logger.info(
                        f"Analysis progress: {milestone}%"
                    )

                    logged_progress.add(
                        milestone
                    )

            if progress_callback and (
                index % 5 == 0
                or index == total_files
            ):

                progress_callback(
                    progress,
                    recording
                )

            metadata, status = process_recording(
                recording,
                db
            )

            if status == "processed":

                processed_count += 1

                metadata_list.append(
                    metadata
                )

            elif status == "zero_byte":

                zero_byte_skipped += 1

            elif status == "metadata_error":

                metadata_error_skipped += 1

        db.commit()

        gaps = GapDetector.detect(
            metadata_list
        )

        for gap in gaps:

            db.insert_gap(
                gap
            )

        db.commit()

        if metadata_list:

            camera_stats, date_stats = (
                StatisticsCalculator.calculate(
                    metadata_list,
                    gaps
                )
            )

        else:

            camera_stats = {}

            date_stats = db.get_date_statistics()

        #
        # -----------------------------------------
        # Intelligent Analytics
        # -----------------------------------------
        #

        analytics_recordings = db.get_recordings_for_analytics()

        duration_recordings = (
            db.get_recordings_for_duration_consistency()
        )

        configuration_groups = AnalyticsEngine.group_by_configuration(
            analytics_recordings
        )

        configuration_statistics = (
            AnalyticsEngine.calculate_camera_statistics(
                configuration_groups
            )
        )

        size_anomalies = (
            AnalyticsEngine.detect_size_anomalies(
                configuration_statistics
            )
        )

        gap_statistics = (
            AnalyticsEngine.calculate_gap_statistics(
                db
            )
        )

        camera_health = (
            AnalyticsEngine.calculate_camera_health(
                configuration_statistics,
                gap_statistics,
                size_anomalies
            )
        )

        motion_activity = (
            AnalyticsEngine.calculate_motion_activity(
                size_anomalies
            )
        )

        camera_utilization = (
            AnalyticsEngine.calculate_camera_utilization(
                configuration_statistics,
                motion_activity
            )
        )

        duration_consistency = (
            AnalyticsEngine.calculate_duration_consistency(
                duration_recordings
            )
        )

        storage_forecast = (
            AnalyticsEngine.calculate_storage_forecast(
                date_stats
            )
        )

        last_file = None

        if metadata_list:

            last_file = metadata_list[-1]["file_name"]

        db.update_processing_status(
            root_folder,
            last_file
        )

        db.commit()

        logger.info("=" * 40)

        logger.info("Analysis completed successfully.")

        logger.info(
            f"Total files discovered      : {len(recordings)}"
        )

        logger.info(
            f"Already processed           : {already_processed}"
        )

        logger.info(
            f"Successfully processed      : {processed_count}"
        )

        logger.info(
            f"Zero-byte files skipped     : {zero_byte_skipped}"
        )

        logger.info(
            f"Metadata errors skipped     : {metadata_error_skipped}"
        )

        logger.info(
            f"Gaps detected               : {len(gaps)}"
        )

        logger.info(
            f"Size anomalies detected     : "
            f"{sum(report.anomaly for report in size_anomalies)}"
        )

        logger.info(
            f"Camera health reports       : "
            f"{len(camera_health)}"
        )

        logger.info("=" * 40)

        return {

            "metadata": metadata_list,

            "gaps": gaps,

            "camera_stats": camera_stats,

            "date_stats": date_stats,

            "size_anomalies": size_anomalies,

            "gap_statistics": gap_statistics,

            "camera_health": camera_health,

            "motion_activity": motion_activity,

            "storage_forecast": storage_forecast,

            "camera_utilization": camera_utilization,

            "duration_consistency": duration_consistency,

            "total_files_found": len(recordings),

            "files_processed": processed_count,

            "already_processed": already_processed,

            "zero_byte_files": zero_byte_skipped,

            "metadata_errors": metadata_error_skipped,

            "message": "Analysis completed."

        }

    finally:

        db.close()

        logger.info(
            "Analysis finished."
        )