from collections import defaultdict


class StatisticsCalculator:

    @staticmethod
    def calculate(metadata_list, gaps):

        camera_stats = defaultdict(lambda: {
            "total_files": 0,
            "total_duration": 0,
            "total_storage": 0,
            "gap_count": 0,
            "missing_duration": 0
        })

        date_stats = defaultdict(lambda: {
            "cameras": set(),
            "total_files": 0,
            "total_duration": 0,
            "total_storage": 0,
            "combined_gaps": 0,
            "missing_duration": 0
        })

        # ----------------------------
        # Recording Statistics
        # ----------------------------

        for recording in metadata_list:

            camera = recording["camera"]
            date = recording["date"]

            camera_stats[camera]["total_files"] += 1
            camera_stats[camera]["total_duration"] += recording["duration"]
            camera_stats[camera]["total_storage"] += recording["file_size"]

            date_stats[date]["cameras"].add(camera)
            date_stats[date]["total_files"] += 1
            date_stats[date]["total_duration"] += recording["duration"]
            date_stats[date]["total_storage"] += recording["file_size"]

        # ----------------------------
        # Gap Statistics
        # ----------------------------

        for gap in gaps:

            camera = gap["camera"]

            duration = gap["gap_duration"].total_seconds()

            camera_stats[camera]["gap_count"] += 1
            camera_stats[camera]["missing_duration"] += duration

            # Find the recording date using the gap start time
            date = gap["gap_start"].date()

            date_stats[date]["combined_gaps"] += 1
            date_stats[date]["missing_duration"] += duration

        # Convert camera sets into counts

        for date in date_stats:

            date_stats[date]["total_cameras"] = len(
                date_stats[date]["cameras"]
            )

            del date_stats[date]["cameras"]

        return camera_stats, date_stats