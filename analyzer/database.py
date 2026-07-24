import psycopg2
from datetime import datetime
from utils.logger import logger


class DatabaseManager:

    def __init__(
        self,
        database,
        user,
        password,
        host="localhost",
        port="5432"
    ):

        try:

            self.connection = psycopg2.connect(
                database=database,
                user=user,
                password=password,
                host=host,
                port=port
            )

            self.cursor = self.connection.cursor()

            logger.info(
                "Connected to PostgreSQL."
            )

        except Exception:

            logger.exception(
                "Failed to connect to PostgreSQL."
            )

            raise

    def insert_recording(self, recording):

        query = """
        INSERT INTO recordings
        (
            recording_date,
            camera_id,
            file_name,
            full_path,
            file_size,
            start_timestamp,
            end_timestamp,
            duration,
            codec,
            resolution,
            fps,
            bitrate
        )

        VALUES
        (
            %s, %s, %s, %s,
            %s, %s, %s, %s,
            %s, %s, %s, %s
        )

        ON CONFLICT (full_path)
        DO NOTHING;
        """

        values = (

            recording["date"],
            recording["camera"],
            recording["file_name"],
            recording["full_path"],
            recording["file_size"],
            recording["start_time"],
            recording["end_time"],
            recording["duration"],

            recording["codec"],
            recording["resolution"],
            recording["fps"],
            recording["bitrate"]

        )

        try:
            self.cursor.execute(query, values)

        except Exception:
            self.connection.rollback()
            logger.exception(
                "Failed to insert recording into database."
            )
            raise

    def insert_gap(self, gap):

        query = """
        INSERT INTO gaps
        (
            recording_date,
            camera_id,
            gap_start,
            gap_end,
            gap_duration
        )

        VALUES
        (
            %s, %s, %s, %s, %s
        )

        ON CONFLICT
        (
            camera_id,
            gap_start,
            gap_end
        )

        DO NOTHING;
        """

        values = (

            gap["gap_start"].date(),
            gap["camera"],
            gap["gap_start"],
            gap["gap_end"],
            gap["gap_duration"].total_seconds()
        )


        try:

            self.cursor.execute(query, values)

        except Exception:

            self.connection.rollback()
            logger.exception(
                "Failed to insert gap into database."
            )
            raise

    def update_processing_status(
        self,
        folder,
        last_file
    ):

        self.cursor.execute(
            "DELETE FROM processing_status"
        )

        query = """
        INSERT INTO processing_status
        (
            last_scanned_folder,
            last_processed_file,
            last_scan_timestamp
        )

        VALUES
        (
            %s,
            %s,
            %s
        );
        """

        values = (

            folder,
            last_file,
            datetime.now()

        )

        self.cursor.execute(query, values)

    def get_dashboard_statistics(self):

        query = """
        SELECT

            COUNT(*) AS total_recordings,

            COALESCE(SUM(file_size), 0),

            COALESCE(SUM(duration), 0),

            COUNT(DISTINCT camera_id),

            COUNT(DISTINCT recording_date)

        FROM recordings;
        """

        self.cursor.execute(query)

        result = self.cursor.fetchone()

        self.cursor.execute(
            "SELECT COUNT(*) FROM gaps;"
        )

        total_gaps = self.cursor.fetchone()[0]

        return {

            "recordings": result[0],

            "storage": result[1],

            "duration": result[2],

            "cameras": result[3],

            "dates": result[4],

            "gaps": total_gaps

        }
    
    def get_dates(self):

        query = """
        SELECT DISTINCT recording_date
        FROM recordings
        ORDER BY recording_date;
        """

        self.cursor.execute(query)

        return [
            row[0]
            for row in self.cursor.fetchall()
        ]

    def get_cameras(self, recording_date):

        query = """
        SELECT camera_id
        FROM (
            SELECT DISTINCT camera_id
            FROM recordings
            WHERE recording_date = %s
        ) AS cameras
        ORDER BY camera_id::INTEGER;
        """

        self.cursor.execute(
            query,
            (recording_date,)
        )

        return [
            row[0]
            for row in self.cursor.fetchall()
        ]

    def commit(self):

        try:

            self.connection.commit()

            logger.info(
                "Changes committed to database."
            )

        except Exception:

            self.connection.rollback()

            logger.exception(
                "Database commit failed."
            )

            raise

    def close(self):

        try:

            self.cursor.close()

            self.connection.close()

            logger.info(
                "Database connection closed."
            )

        except Exception:

            logger.exception(
                "Failed to close database connection."
            )

    def get_camera_statistics(
        self,
        recording_date,
        camera_id
    ):

        query = """
        SELECT

            COUNT(*),

            COALESCE(SUM(duration),0),

            COALESCE(SUM(file_size),0)

        FROM recordings

        WHERE recording_date = %s

        AND camera_id = %s;
        """

        self.cursor.execute(

            query,

            (
                recording_date,
                camera_id
            )

        )

        result = self.cursor.fetchone()

        return {

            "recordings": result[0],

            "duration": result[1],

            "storage": result[2]

        }
    
    def get_missing_duration(
        self,
        recording_date,
        camera_id
    ):

        query = """
        SELECT

            COALESCE(SUM(gap_duration), 0)

        FROM gaps

        WHERE recording_date = %s

        AND camera_id = %s;
        """

        self.cursor.execute(

            query,

            (
                recording_date,
                camera_id
            )

        )

        return self.cursor.fetchone()[0]
    
    def get_gap_list(
        self,
        recording_date,
        camera_id
    ):

        query = """
        SELECT

            gap_start,
            gap_end,
            gap_duration

        FROM gaps

        WHERE recording_date = %s

        AND camera_id = %s

        ORDER BY gap_start;
        """

        self.cursor.execute(

            query,

            (
                recording_date,
                camera_id
            )

        )

        return self.cursor.fetchall()
    
    def get_recordings_for_analytics(self):

        query = """
        SELECT

            camera_id,

            file_size,

            duration,

            codec,

            resolution,

            fps,

            bitrate

        FROM recordings

        WHERE

            codec IS NOT NULL

            AND resolution IS NOT NULL

            AND fps IS NOT NULL

            AND bitrate IS NOT NULL;
        """

        self.cursor.execute(query)

        return self.cursor.fetchall()
    
    def get_recordings_for_duration_consistency(self):

        query = """
        SELECT

            camera_id,

            file_name,

            duration

        FROM recordings;
        """

        self.cursor.execute(query)

        return self.cursor.fetchall()
    
    def recording_exists(
        self,
        full_path
    ):

        query = """
        SELECT EXISTS
        (
            SELECT 1

            FROM recordings

            WHERE full_path = %s
        );
        """

        self.cursor.execute(
            query,
            (full_path,)
        )

        return self.cursor.fetchone()[0]
    
    def get_gap_frequency_by_camera(self):

        query = """
        SELECT
            camera_id,
            COUNT(*) AS gap_count
        FROM gaps
        GROUP BY camera_id
        ORDER BY camera_id;
        """

        self.cursor.execute(query)

        results = self.cursor.fetchall()

        return {
            row[0]: row[1]
            for row in results
        }
    
    def get_gap_duration_by_camera(self):

        query = """
        SELECT
            camera_id,
            SUM(gap_duration) AS total_gap_duration
        FROM gaps
        GROUP BY camera_id
        ORDER BY camera_id;
        """

        self.cursor.execute(query)

        results = self.cursor.fetchall()

        return {
            row[0]: row[1]
            for row in results
        }
    
    def get_gap_frequency_by_hour(self):

        query = """
        SELECT
            EXTRACT(HOUR FROM gap_start) AS hour,
            COUNT(*) AS gap_count
        FROM gaps
        GROUP BY hour
        ORDER BY hour;
        """

        self.cursor.execute(query)

        results = self.cursor.fetchall()

        return {
            int(row[0]): row[1]
            for row in results
        }
    
    def get_gap_frequency_by_day(self):

        query = """
        SELECT
            recording_date,
            COUNT(*) AS gap_count
        FROM gaps
        GROUP BY recording_date
        ORDER BY recording_date;
        """

        self.cursor.execute(query)

        results = self.cursor.fetchall()

        return {
            row[0]: row[1]
            for row in results
        }
    
    def get_date_statistics(self):
        """
        Returns date-wise total storage in the same format expected by
        Storage Forecast.
        """

        query = """
        SELECT
            recording_date,
            SUM(file_size) AS total_storage
        FROM recordings
        GROUP BY recording_date
        ORDER BY recording_date;
        """

        self.cursor.execute(query)

        rows = self.cursor.fetchall()

        date_stats = {}

        for row in rows:

            recording_date = row[0]
            total_storage = row[1]

            date_stats[recording_date] = {
                "total_storage": total_storage
            }

        return date_stats