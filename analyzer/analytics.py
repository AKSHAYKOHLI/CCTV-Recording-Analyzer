from collections import defaultdict

from analyzer.models import (
    RecordingConfiguration,
    CameraStatistics,
    SizeAnomalyReport,
    GapHeatmapReport,
    CameraHealthReport,
    MotionActivityReport,
    StorageForecastReport,
    CameraUtilizationReport,
    DurationConsistencyReport
)

DEFAULT_DISK_CAPACITY_GB = 500

class AnalyticsEngine:

    @staticmethod
    def group_by_configuration(recordings):

        groups = defaultdict(list)

        for recording in recordings:

            (
                camera,
                file_size_bytes,
                duration_seconds,
                codec,
                resolution,
                fps,
                bitrate_bps
            ) = recording

            configuration = RecordingConfiguration(

                codec=codec,

                resolution=resolution,

                fps=fps,

                bitrate_bps=bitrate_bps

            )

            groups[configuration].append({

                "camera": camera,

                "file_size_bytes": file_size_bytes,

                "duration_seconds": duration_seconds

            })

        return groups

    @staticmethod
    def calculate_camera_statistics(groups):

        configuration_statistics = {}

        for configuration, recordings in groups.items():

            camera_totals = {}

            for recording in recordings:

                camera = recording["camera"]

                if camera not in camera_totals:

                    camera_totals[camera] = {

                        "total_size_bytes": 0,

                        "total_duration_seconds": 0

                    }

                camera_totals[camera]["total_size_bytes"] += (
                    recording["file_size_bytes"]
                )

                camera_totals[camera]["total_duration_seconds"] += (
                    recording["duration_seconds"]
                )

            camera_statistics = []

            for camera, totals in camera_totals.items():

                if totals["total_duration_seconds"] > 0:

                    avg_size_mb_per_min = round(

                        (
                            totals["total_size_bytes"]
                            / 1024
                            / 1024
                        )

                        /

                        (
                            totals["total_duration_seconds"] / 60
                        ),

                        2

                    )

                else:

                    avg_size_mb_per_min = 0.0

                camera_statistics.append(

                    CameraStatistics(

                        camera=camera,

                        total_size_bytes=totals["total_size_bytes"],

                        total_duration_seconds=totals["total_duration_seconds"],

                        avg_size_mb_per_min=avg_size_mb_per_min

                    )

                )

            configuration_statistics[configuration] = camera_statistics

        return configuration_statistics

    @staticmethod
    def calculate_expected_configuration_average(
        configuration_statistics
    ):

        expected_averages = {}

        for configuration, cameras in configuration_statistics.items():

            if len(cameras) == 0:

                continue

            total = sum(

                camera.avg_size_mb_per_min

                for camera in cameras

            )

            expected_average = round(

                total / len(cameras),

                2

            )

            expected_averages[configuration] = expected_average

        return expected_averages
    
    @staticmethod
    def detect_size_anomalies(
        configuration_statistics,
        deviation_threshold_percent=20
    ):

        reports = []

        for configuration, cameras in configuration_statistics.items():

            if len(cameras) < 2:

                continue

            for current_camera in cameras:

                other_cameras = [

                    camera

                    for camera in cameras

                    if camera.camera != current_camera.camera

                ]

                if len(other_cameras) == 0:

                    continue

                expected = round(

                    sum(

                        camera.avg_size_mb_per_min

                        for camera in other_cameras

                    )

                    /

                    len(other_cameras),

                    2

                )

                if expected == 0:

                    deviation = 0.0

                else:

                    deviation = round(

                        (

                            current_camera.avg_size_mb_per_min
                            -
                            expected

                        )

                        /

                        expected

                        * 100,

                        2

                    )

                anomaly = (

                    abs(deviation)

                    >

                    deviation_threshold_percent

                )

                if anomaly:

                    if deviation > 0:

                        possible_cause = (

                            "Recording size significantly higher "

                            "than comparable cameras. Possible "

                            "causes include increased scene "

                            "activity, higher bitrate, or encoder "

                            "configuration differences."

                        )

                    else:

                        possible_cause = (

                            "Recording size significantly lower "

                            "than comparable cameras. Possible "

                            "causes include reduced scene "

                            "activity, lower bitrate, or recording "

                            "quality issues."

                        )

                else:

                    possible_cause = ""

                reports.append(

                    SizeAnomalyReport(

                        configuration=configuration,

                        camera=current_camera.camera,

                        expected_mb_per_min=expected,

                        actual_mb_per_min=current_camera.avg_size_mb_per_min,

                        deviation_percent=deviation,

                        anomaly=anomaly,

                        possible_cause=possible_cause

                    )

                )

        return reports
    
    @staticmethod
    def determine_gap_cause(
        gap_count,
        total_gap_duration_seconds
    ):

        if gap_count >= 10:

            return "Network Issue"

        elif total_gap_duration_seconds >= 86400:

            return "Storage Problem"

        elif total_gap_duration_seconds >= 1800:

            return "Camera Reboot"

        elif gap_count >= 5:

            return "NVR Overload"

        else:

            return "Unknown"
        
    @staticmethod
    def calculate_gap_statistics(database):

        gap_frequency = database.get_gap_frequency_by_camera()

        gap_duration = database.get_gap_duration_by_camera()

        hour_distribution = database.get_gap_frequency_by_hour()

        day_distribution = database.get_gap_frequency_by_day()

        camera_reports = []

        cameras = sorted(
            set(gap_frequency.keys())
            | set(gap_duration.keys()),
            key=lambda x: int(x)
        )

        for camera in cameras:

            gap_count = gap_frequency.get(
                camera,
                0
            )

            total_gap_duration = gap_duration.get(
                camera,
                0
            )

            cause = AnalyticsEngine.determine_gap_cause(
                gap_count,
                total_gap_duration
            )

            report = GapHeatmapReport(

                camera=camera,

                gap_count=gap_count,

                total_gap_duration_seconds=total_gap_duration,

                likely_cause=cause

            )

            camera_reports.append(report)

        return {

            "camera_reports": camera_reports,

            "hour_distribution": hour_distribution,

            "day_distribution": day_distribution

        }
    
    @staticmethod
    def determine_health_status(score):

        if score >= 90:

            return "Excellent"

        elif score >= 75:

            return "Good"

        elif score >= 60:

            return "Warning"

        elif score >=40:

            return "Poor"

        return "Critical"

    @staticmethod
    def calculate_camera_health(
        configuration_statistics,
        gap_statistics,
        size_anomalies
    ):

        #
        # Gap lookup
        #

        gap_lookup = {

            report.camera: report

            for report in gap_statistics["camera_reports"]

        }

        #
        # Camera statistics lookup
        #

        camera_lookup = {}

        for configuration, cameras in configuration_statistics.items():

            for camera in cameras:

                camera_lookup[camera.camera] = camera

        #
        # Size anomaly lookup
        #

        anomaly_lookup = {

            report.camera: report

            for report in size_anomalies

        }

        camera_health_reports = []

        #
        # Calculate health for every camera
        #

        for camera_name in sorted(
            camera_lookup.keys(),
            key=int
        ):

            #
            # -----------------------------
            # Gap Score (40%)
            # -----------------------------
            #

            gap = gap_lookup.get(camera_name)

            if gap:

                #
                # Gap frequency score
                #

                gap_score = max(

                    50,

                    100 - (gap.gap_count * 10)

                )

                #
                # Missing duration score
                #

                missing_score = max(

                    0,

                    100 -

                    (

                        gap.total_gap_duration_seconds
                        /
                        86400

                    ) * 100

                )

            else:

                gap_score = 100

                missing_score = 100

            #
            # -----------------------------
            # Storage Consistency (30%)
            # -----------------------------
            #

            storage_score = 100

            anomaly = anomaly_lookup.get(
                camera_name
            )

            if anomaly and anomaly.anomaly:

                deviation = abs(
                    anomaly.deviation_percent
                )

                if deviation >= 100:

                    storage_score = 40

                elif deviation >= 50:

                    storage_score = 60

                elif deviation >= 20:

                    storage_score = 80

            #
            # -----------------------------
            # Final weighted score
            # -----------------------------
            #

            final_score = round(

                gap_score * 0.40 +

                missing_score * 0.30 +

                storage_score * 0.30

            )

            final_score = max(

                0,

                min(

                    100,

                    final_score

                )

            )

            camera_health_reports.append(

                CameraHealthReport(

                    camera=camera_name,

                    health_score=final_score,

                    status=AnalyticsEngine.determine_health_status(
                        final_score
                    )

                )

            )

        return camera_health_reports
    
    @staticmethod
    def calculate_motion_activity(size_anomalies):

        camera_motion = defaultdict(list)

        for report in size_anomalies:

            if report.expected_mb_per_min == 0:
                continue

            motion_index = (
                report.actual_mb_per_min
                /
                report.expected_mb_per_min
            )

            camera_motion[report.camera].append(
                motion_index
            )

        motion_reports = []

        for camera in sorted(
            camera_motion.keys(),
            key=lambda x: int(x)
        ):

            avg_motion = round(

                sum(camera_motion[camera])

                /

                len(camera_motion[camera]),

                2

            )

            if avg_motion < 0.50:

                category = "Very Low"
                interpretation = (
                    "Likely static scene or low activity"
                )

            elif avg_motion < 0.80:

                category = "Low"
                interpretation = "Light Activity"

            elif avg_motion <= 1.20:

                category = "Normal"
                interpretation = "Normal Activity"

            elif avg_motion <= 1.80:

                category = "High"
                interpretation = (
                    "Heavy Traffic / Crowd Gathering"
                )

            else:

                category = "Very High"
                interpretation = (
                    "Possible heavy traffic, crowd activity, "
                    "camera vibration, or weather effects."
                )

            motion_reports.append(

                MotionActivityReport(

                    camera=camera,

                    motion_index=avg_motion,

                    category=category,

                    interpretation=interpretation

                )

            )

        return motion_reports
    
    @staticmethod
    def calculate_storage_forecast(
        date_statistics,
        disk_capacity_gb=DEFAULT_DISK_CAPACITY_GB
    ):
        """
        Calculates storage growth trends and forecasts future storage usage.

        Parameters
        ----------
        date_statistics : dict
            Date-wise statistics generated by StatisticsCalculator.

        disk_capacity_gb : float
            Assumed storage capacity used to estimate remaining retention.

        Returns
        -------
        StorageForecastReport
        """
        if len(date_statistics) < 2:

            return StorageForecastReport(
                daily_growth_mb=0,
                weekly_growth_mb=0,
                monthly_growth_mb=0,
                predicted_7_day_mb=0,
                predicted_30_day_mb=0,
                estimated_retention_days=0,
                growth_status="Insufficient Data"
            )
        
        # Sort recording dates chronologically
        sorted_dates = sorted(date_statistics.keys())

        storage_history = []

        for date in sorted_dates:

            storage_mb = (
                date_statistics[date]["total_storage"]
                / (1024 * 1024)
            )

            storage_history.append(storage_mb)

        daily_growth = (
            sum(storage_history)
            / len(storage_history)
        )

        current_storage = sum(storage_history)

        weekly_growth = daily_growth * 7

        monthly_growth = daily_growth * 30

        predicted_7_day = current_storage + weekly_growth

        predicted_30_day = current_storage + monthly_growth

        capacity_mb = disk_capacity_gb * 1024

        remaining_storage = max(0, capacity_mb - current_storage)

        if daily_growth > 0:

            estimated_retention = (
                remaining_storage
                / daily_growth
            )

        else:

            estimated_retention = float("inf")

        if daily_growth ==0:

            growth_status = "Stable"

        elif daily_growth <= 50:

            growth_status = "Normal"

        elif daily_growth <= 100:

            growth_status = "High Growth"

        else:

            growth_status = "Critical Growth"

        return StorageForecastReport(

            daily_growth_mb=daily_growth,

            weekly_growth_mb=weekly_growth,

            monthly_growth_mb=monthly_growth,

            predicted_7_day_mb=predicted_7_day,

            predicted_30_day_mb=predicted_30_day,

            estimated_retention_days=estimated_retention,

            growth_status=growth_status

        )
    
    @staticmethod
    def calculate_camera_utilization(
        configuration_statistics,
        motion_activity
    ):

        motion_lookup = {

            report.camera: report.motion_index

            for report in motion_activity

        }

        camera_data = []

        #
        # Collect all camera statistics
        #

        for statistics in configuration_statistics.values():

            for camera in statistics:

                storage_mb = (
                    camera.total_size_bytes
                    / 1024
                    / 1024
                )

                recording_minutes = (
                    camera.total_duration_seconds
                    / 60
                )

                motion_index = motion_lookup.get(
                    camera.camera,
                    0.0
                )

                camera_data.append({

                    "camera": camera.camera,

                    "storage_mb": storage_mb,

                    "recording_minutes": recording_minutes,

                    "motion_index": motion_index

                })

        #
        # Nothing to rank
        #

        if not camera_data:

            return {

                "most_active": [],

                "least_active": []

            }

        #
        # Find maximum values for normalization
        #

        max_storage = max(

            camera["storage_mb"]

            for camera in camera_data

        )

        max_duration = max(

            camera["recording_minutes"]

            for camera in camera_data

        )

        max_motion = max(

            camera["motion_index"]

            for camera in camera_data

        )

        utilization_reports = []

        #
        # Calculate normalized utilization score
        #

        for camera in camera_data:

            normalized_storage = (

                camera["storage_mb"] / max_storage

                if max_storage > 0

                else 0

            )

            normalized_duration = (

                camera["recording_minutes"] / max_duration

                if max_duration > 0

                else 0

            )

            normalized_motion = (

                camera["motion_index"] / max_motion

                if max_motion > 0

                else 0

            )

            utilization_score = round(

                (

                    normalized_storage

                    +

                    normalized_duration

                    +

                    normalized_motion

                )

                / 3

                * 100,

                2

            )

            utilization_reports.append(

                CameraUtilizationReport(

                    camera=camera["camera"],

                    daily_recording_volume_minutes=round(
                        camera["recording_minutes"],
                        2
                    ),

                    storage_mb=round(
                        camera["storage_mb"],
                        2
                    ),

                    motion_index=round(
                        camera["motion_index"],
                        2
                    ),

                    utilization_score=utilization_score

                )

            )

        #
        # Sort descending
        #

        utilization_reports.sort(

            key=lambda report: report.utilization_score,

            reverse=True

        )

        count = min(

            10,

            len(utilization_reports)

        )

        return {

            "most_active": utilization_reports[:count],

            "least_active": utilization_reports[-count:][::-1]

        }
    
    @staticmethod
    def calculate_duration_consistency(
        metadata_list,
        expected_duration=120,
        tolerance=5
    ):

        reports = []

        for recording in metadata_list:

            camera = recording[0]

            file_name = recording[1]

            duration = recording[2]

            deviation = round(

                duration - expected_duration,

                2

            )

            if duration == 0:

                status = "Zero Duration"

                cause = "Recording corruption or encoder failure"

            elif duration < (expected_duration - tolerance):

                status = "Too Short"

                cause = "Camera reboot or unexpected shutdown"

            elif duration > (expected_duration + tolerance):

                status = "Too Long"

                cause = "Encoder restart or recording delay"

            else:

                status = "Normal"

                cause = "-"

            reports.append(

                DurationConsistencyReport(

                    camera=camera,

                    file_name=file_name,

                    expected_duration_seconds=expected_duration,

                    actual_duration_seconds=round(
                        duration,
                        2
                    ),

                    deviation_seconds=deviation,

                    status=status,

                    possible_cause=cause

                )

            )

        return reports