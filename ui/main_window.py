from email import header

from PyQt6.QtCore import (
    QThread,
    Qt
)
from PyQt6.QtGui import QColor
from ui.worker import AnalysisWorker
from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QLineEdit,
    QFileDialog,
    QVBoxLayout,
    QHBoxLayout,
    QProgressBar,
    QGroupBox,
    QComboBox,
    QListWidget,
    QTableWidget,
    QTabWidget,
    QTableWidgetItem,
    QAbstractItemView,
    QHeaderView
)
from analyzer.database import DatabaseManager
from utils.formatting import (
    format_interval,
    format_size,
    format_duration
)
from config.database import get_database
from analyzer.monitor import FolderMonitor
from analyzer.analysis import run_live_analysis
from analyzer.controller import AnalysisController
from utils.logger import logger



class MainWindow(QWidget):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("CCTV Recording Analyzer - Version 3.0")

        self.setMinimumSize(1200, 600)

        self.setup_ui()

        self.thread = None

        self.worker = None

        self.controller = AnalysisController()

        self.update_dashboard()

        self.monitor = None

    def create_configuration_section(self):

        self.folder_input = QLineEdit()

        self.folder_input.setPlaceholderText(
            "Select Recording Root Folder..."
        )

        browse_button = QPushButton("Browse")

        browse_button.clicked.connect(
            self.browse_folder
        )

        folder_layout = QHBoxLayout()

        folder_layout.addWidget(self.folder_input)

        folder_layout.addWidget(browse_button)

        self.start_button = QPushButton(
            "Start Analysis"
        )

        self.pause_button = QPushButton(
            "Pause"
        )

        self.resume_button = QPushButton(
            "Resume"
        )

        self.stop_button = QPushButton(
            "Stop"
        )

        self.start_button.clicked.connect(
            self.start_analysis
        )

        self.pause_button.clicked.connect(
            self.pause_analysis
        )

        self.resume_button.clicked.connect(
            self.resume_analysis
        )

        self.stop_button.clicked.connect(
            self.stop_analysis
        )

        button_layout = QHBoxLayout()

        button_layout.addWidget(
            self.start_button
        )

        button_layout.addWidget(
            self.pause_button
        )

        button_layout.addWidget(
            self.resume_button
        )

        button_layout.addWidget(
            self.stop_button
        )

        self.pause_button.setEnabled(False)

        self.resume_button.setEnabled(False)

        self.stop_button.setEnabled(False)

        self.main_layout.addLayout(
            folder_layout
        )

        self.main_layout.addLayout(
            button_layout
        )


    def create_progress_section(self):

        self.progress_bar = QProgressBar()

        self.progress_bar.setValue(0)

        self.status_label = QLabel(
            "Status : Ready"
        )

        self.folder_label = QLabel(
            "Folder : -"
        )

        self.camera_label = QLabel(
            "Camera : -"
        )

        self.file_label = QLabel(
            "File : -"
        )

        self.main_layout.addWidget(
            self.progress_bar
        )

        self.main_layout.addWidget(
            self.status_label
        )

        self.main_layout.addWidget(
            self.folder_label
        )

        self.main_layout.addWidget(
            self.camera_label
        )

        self.main_layout.addWidget(
            self.file_label
        )

    def create_dashboard_section(self):

        dashboard_group = QGroupBox("Database Summary")

        dashboard_layout = QVBoxLayout()

        self.recordings_label = QLabel(
            "Total Recordings : 0"
        )

        self.storage_label = QLabel(
            "Total Storage : 0 Bytes"
        )

        self.duration_label = QLabel(
            "Total Duration : 0 sec"
        )

        self.cameras_label = QLabel(
            "Total Cameras : 0"
        )

        self.dates_label = QLabel(
            "Total Dates : 0"
        )

        self.gaps_label = QLabel(
            "Total Gaps : 0"
        )

        dashboard_layout.addWidget(
            self.recordings_label
        )

        dashboard_layout.addWidget(
            self.storage_label
        )

        dashboard_layout.addWidget(
            self.duration_label
        )

        dashboard_layout.addWidget(
            self.cameras_label
        )

        dashboard_layout.addWidget(
            self.dates_label
        )

        dashboard_layout.addWidget(
            self.gaps_label
        )

        dashboard_group.setLayout(
            dashboard_layout
        )

        self.top_layout.addWidget(
            dashboard_group
        )
   
    def create_query_section(self):

        query_group = QGroupBox("Query Panel")

        query_layout = QVBoxLayout()

        self.date_combo = QComboBox()

        self.date_combo.currentTextChanged.connect(
            self.load_cameras
        )

        self.camera_combo = QComboBox()

        self.load_button = QPushButton(
            "Load Statistics"
        )

        self.load_button.clicked.connect(
            self.load_statistics
        )

        self.query_recordings = QLabel(
            "Recordings : -"
        )

        self.query_duration = QLabel(
            "Duration : -"
        )

        self.query_storage = QLabel(
            "Storage : -"
        )

        self.query_missing = QLabel(
            "Missing Duration : -"
        )

        self.gap_list = QListWidget()

        query_layout.addWidget(
            QLabel("Date")
        )

        query_layout.addWidget(
            self.date_combo
        )

        query_layout.addWidget(
            QLabel("Camera")
        )

        query_layout.addWidget(
            self.camera_combo
        )

        query_layout.addWidget(
            self.load_button
        )

        query_layout.addWidget(
            self.query_recordings
        )

        query_layout.addWidget(
            self.query_duration
        )

        query_layout.addWidget(
            self.query_storage
        )

        query_layout.addWidget(
            self.query_missing
        )

        query_layout.addWidget(
            QLabel("Gap List")
        )

        query_layout.addWidget(
            self.gap_list
        )

        query_group.setLayout(
            query_layout
        )

        self.top_layout.addWidget(
            query_group
        )
        
    def create_anomaly_section(self):

        anomaly_group = QGroupBox(
            "Size Anomaly Report"
        )

        layout = QVBoxLayout()

        self.anomaly_table = QTableWidget()

        self.anomaly_table.setColumnCount(5)

        self.anomaly_table.setHorizontalHeaderLabels(
            [
                "Camera",
                "Expected\n(MB/min)",
                "Actual\n(MB/min)",
                "Deviation",
                "Possible Cause"
            ]
        )

        self.anomaly_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.anomaly_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.anomaly_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.anomaly_table.verticalHeader().setVisible(False)

        self.anomaly_table.horizontalHeader().setStretchLastSection(
            True
        )

        header = self.anomaly_table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setStretchLastSection(True)

        layout.addWidget(
            self.anomaly_table
        )

        anomaly_group.setLayout(
            layout
        )

        self.bottom_layout.addWidget(
            anomaly_group,
            1
        )

    def create_gap_analysis_section(self):

        gap_group = QGroupBox(
            "Gap Analysis"
        )

        layout = QVBoxLayout()

        self.gap_tabs = QTabWidget()

        #
        # Camera Summary
        #

        self.camera_gap_table = QTableWidget()

        self.camera_gap_table.setColumnCount(4)

        self.camera_gap_table.setHorizontalHeaderLabels(
            [
                "Camera",
                "Gap Count",
                "Missing Time",
                "Likely Cause"
            ]
        )

        self.camera_gap_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.camera_gap_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.camera_gap_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.camera_gap_table.verticalHeader().setVisible(False)

        header = self.camera_gap_table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setStretchLastSection(True)

        #
        # Hour Distribution
        #

        self.hour_gap_table = QTableWidget()

        self.hour_gap_table.setColumnCount(2)

        self.hour_gap_table.setHorizontalHeaderLabels(
            [
                "Hour",
                "Gap Count"
            ]
        )

        self.hour_gap_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.hour_gap_table.verticalHeader().setVisible(False)

        header = self.hour_gap_table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        #
        # Day Distribution
        #

        self.day_gap_table = QTableWidget()

        self.day_gap_table.setColumnCount(2)

        self.day_gap_table.setHorizontalHeaderLabels(
            [
                "Date",
                "Gap Count"
            ]
        )

        self.day_gap_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.day_gap_table.verticalHeader().setVisible(False)

        header = self.day_gap_table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.gap_tabs.addTab(
            self.camera_gap_table,
            "Camera Summary"
        )

        self.gap_tabs.addTab(
            self.hour_gap_table,
            "Hour Distribution"
        )

        self.gap_tabs.addTab(
            self.day_gap_table,
            "Day Distribution"
        )

        layout.addWidget(
            self.gap_tabs
        )

        gap_group.setLayout(
            layout
        )

        self.bottom_layout.addWidget(
            gap_group,
            1
        )

    def create_camera_health_section(self):

        health_group = QGroupBox(
            "Camera Health"
        )

        layout = QVBoxLayout()

        self.camera_health_table = QTableWidget()

        self.camera_health_table.setColumnCount(3)

        self.camera_health_table.setHorizontalHeaderLabels(
            [
                "Camera",
                "Health Score",
                "Status"
            ]
        )

        self.camera_health_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.camera_health_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.camera_health_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.camera_health_table.verticalHeader().setVisible(False)

        header = self.camera_health_table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(
            self.camera_health_table
        )

        health_group.setLayout(
            layout
        )

        self.bottom_layout.addWidget(
            health_group,
            1
        )

    def create_motion_activity_section(self):

        motion_group = QGroupBox(
            "Motion Activity"
        )

        layout = QVBoxLayout()

        self.motion_activity_table = QTableWidget()

        self.motion_activity_table.setColumnCount(4)

        self.motion_activity_table.setHorizontalHeaderLabels(
            [
                "Camera",
                "Motion Index",
                "Category",
                "Interpretation"
            ]
        )

        self.motion_activity_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.motion_activity_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.motion_activity_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.motion_activity_table.verticalHeader().setVisible(False)

        header = self.motion_activity_table.horizontalHeader()

        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(
            self.motion_activity_table
        )

        motion_group.setLayout(
            layout
        )

        self.bottom_layout.addWidget(
            motion_group,
            1
        )

    def create_storage_forecast_section(self):

        storage_group = QGroupBox(
            "Storage Forecast"
        )

        layout = QVBoxLayout()

        self.daily_growth_label = QLabel(
            "Daily Growth : 0 MB/day"
        )

        self.weekly_growth_label = QLabel(
            "Weekly Growth : 0 MB"
        )

        self.monthly_growth_label = QLabel(
            "Monthly Growth : 0 MB"
        )

        self.predicted_7_label = QLabel(
            "7-Day Forecast : 0 MB"
        )

        self.predicted_30_label = QLabel(
            "30-Day Forecast : 0 MB"
        )

        self.retention_label = QLabel(
            "Retention : 0 Days"
        )

        self.growth_status_label = QLabel(
            "Status : -"
        )

        layout.addWidget(
            self.daily_growth_label
        )

        layout.addWidget(
            self.weekly_growth_label
        )

        layout.addWidget(
            self.monthly_growth_label
        )

        layout.addWidget(
            self.predicted_7_label
        )

        layout.addWidget(
            self.predicted_30_label
        )

        layout.addWidget(
            self.retention_label
        )

        layout.addWidget(
            self.growth_status_label
        )

        storage_group.setLayout(layout)

        self.bottom_layout.addWidget(
            storage_group,
            2
        )

    def create_camera_utilization_section(self):

        utilization_group = QGroupBox(
            "Camera Utilization"
        )

        layout = QVBoxLayout()

        self.utilization_tabs = QTabWidget()

        #
        # Most Active
        #

        self.most_active_table = QTableWidget()

        self.most_active_table.setColumnCount(5)

        self.most_active_table.setHorizontalHeaderLabels(
            [
                "Camera",
                "Score",
                "Motion",
                "MB",
                "Min"
            ]
        )

        self.most_active_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.most_active_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.most_active_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.most_active_table.verticalHeader().setVisible(False)

        header = self.most_active_table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setStretchLastSection(True)

        #
        # Least Active
        #

        self.least_active_table = QTableWidget()

        self.least_active_table.setColumnCount(5)

        self.least_active_table.setHorizontalHeaderLabels(
            [
                "Camera",
                "Score",
                "Motion",
                "MB",
                "Min"
            ]
        )

        self.least_active_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.least_active_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.least_active_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.least_active_table.verticalHeader().setVisible(False)

        header = self.least_active_table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setStretchLastSection(True)

        self.utilization_tabs.addTab(
            self.most_active_table,
            "Most Active"
        )

        self.utilization_tabs.addTab(
            self.least_active_table,
            "Least Active"
        )

        layout.addWidget(
            self.utilization_tabs
        )

        utilization_group.setLayout(
            layout
        )

        self.bottom_layout.addWidget(
            utilization_group,
            1
        )

    def create_duration_consistency_section(self):

        duration_group = QGroupBox(
            "Duration Consistency"
        )

        layout = QVBoxLayout()

        self.duration_table = QTableWidget()

        self.duration_table.setColumnCount(5)

        self.duration_table.setHorizontalHeaderLabels(
            [
                "Camera",
                "Time",
                "Duration",
                "Status",
                "Possible Cause"
            ]
        )

        self.duration_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.duration_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.duration_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.duration_table.verticalHeader().setVisible(False)

        header = self.duration_table.horizontalHeader()

        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            4,
            QHeaderView.ResizeMode.Stretch
        )

        header.setStretchLastSection(True)

        layout.addWidget(
            self.duration_table
        )

        duration_group.setLayout(
            layout
        )

        self.bottom_layout.addWidget(
            duration_group,
            2
        )

    def setup_ui(self):

        self.main_layout = QVBoxLayout()

        title = QLabel(
            "CCTV Recording Analyzer"
        )

        self.main_layout.addWidget(
            title
        )

        self.create_configuration_section()

        self.create_progress_section()

        #
        # Top Row
        #

        self.top_layout = QHBoxLayout()

        self.create_dashboard_section()

        self.create_analysis_summary_section()

        self.create_query_section()

        self.main_layout.addLayout(
            self.top_layout
        )

        #
        # Bottom Row
        #

        self.bottom_layout = QHBoxLayout()

        self.create_anomaly_section()

        self.create_gap_analysis_section()

        self.create_camera_health_section()

        self.create_motion_activity_section()

        self.create_storage_forecast_section()

        self.create_camera_utilization_section()

        self.create_duration_consistency_section()  

        #
        # Bottom layout proportions
        #

        self.bottom_layout.setStretch(0, 3)   # Size Anomaly

        self.bottom_layout.setStretch(1, 3)   # Gap Analysis

        self.bottom_layout.setStretch(2, 3)   # Camera Health

        self.bottom_layout.setStretch(3, 3)   # Motion Activity

        self.bottom_layout.setStretch(4, 4)   # Storage Forecast

        self.bottom_layout.setStretch(5, 4)   # Camera Utilization

        self.bottom_layout.setStretch(6, 4)   # Duration Consistency

        self.main_layout.addLayout(
            self.bottom_layout
        )
        self.setLayout(
            self.main_layout
        )

    def browse_folder(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Recording Folder"
        )

        if folder:

            self.folder_input.setText(folder)

    def start_analysis(self):

        folder = self.folder_input.text().strip()

        if not folder:

            self.status_label.setText(
                "Status : Please select a folder."
            )

            return

        self.progress_bar.setValue(0)

        self.status_label.setText(
            "Status : Running..."
        )

        self.controller = AnalysisController()

        self.thread = QThread()

        self.worker = AnalysisWorker(
            self.controller,
            folder
        )

        self.worker.moveToThread(self.thread)

        self.thread.started.connect(
            self.worker.run
        )

        self.worker.progress.connect(
            self.update_progress
        )

        self.worker.finished.connect(
            self.analysis_finished
        )

        self.worker.error.connect(
            self.analysis_error
        )

        self.worker.finished.connect(
            self.thread.quit
        )

        self.worker.finished.connect(
            self.worker.deleteLater
        )

        self.thread.finished.connect(
            self.thread.deleteLater
        )

        self.start_button.setEnabled(False)

        self.pause_button.setEnabled(True)

        self.resume_button.setEnabled(False)

        self.stop_button.setEnabled(True)

        self.thread.start()

    def pause_analysis(self):

        if self.worker:

            self.worker.pause()

            self.status_label.setText(
                "Status : Paused"
            )

            self.pause_button.setEnabled(False)

            self.resume_button.setEnabled(True)

    def resume_analysis(self):

        if self.worker:

            self.worker.resume()

            self.status_label.setText(
                "Status : Running..."
            )

            self.pause_button.setEnabled(True)

            self.resume_button.setEnabled(False)

    def stop_analysis(self):

        if self.worker:

            self.worker.stop()

            self.status_label.setText(
                "Status : Stopping..."
            )

            self.pause_button.setEnabled(False)

            self.resume_button.setEnabled(False)

            self.stop_button.setEnabled(False)

    def update_progress(
        self,
        progress,
        recording
    ):

        self.progress_bar.setValue(progress)

        self.status_label.setText(
            "Status : Scanning..."
        )

        self.folder_label.setText(
            f"Folder : {recording.get('date', '-')}"
        )

        self.camera_label.setText(
            f"Camera : {recording.get('camera', '-')}"
        )

        self.file_label.setText(
            f"File : {recording.get('file_name', '-')}"
        )

    def analysis_finished(self, results):

        self.progress_bar.setValue(100)

        self.status_label.setText(

            f"Status : {results['message']}"

        )

        self.update_dashboard()

        self.files_found_summary.setText(
            f"Files Found : {results['total_files_found']}"
        )

        self.files_processed_summary.setText(
            f"Files Processed : {results['files_processed']}"
        )

        self.already_processed_summary.setText(
            f"Already Processed : {results['already_processed']}"
        )

        self.zero_byte_summary.setText(
            f"Zero-byte Files : {results['zero_byte_files']}"
        )

        self.metadata_errors_summary.setText(
            f"Metadata Errors : {results['metadata_errors']}"
        )

        self.size_anomalies_summary.setText(
            f"Size Anomalies : {len(results['size_anomalies'])}"
        )

        self.analysis_summary_group.setEnabled(True)

        self.update_anomaly_table(
            results.get("size_anomalies", [])
        )

        self.update_gap_analysis(
            results["gap_statistics"]
        )

        self.update_camera_health(
            results["camera_health"]
        )

        self.update_motion_activity(
            results["motion_activity"]
        )

        self.update_storage_forecast(
            results["storage_forecast"]
        )

        self.update_camera_utilization(
            results["camera_utilization"]
        )

        self.update_duration_consistency(
            results["duration_consistency"]
        )

        self.start_monitoring(

            self.folder_input.text()

        )

        self.start_button.setEnabled(True)

        self.pause_button.setEnabled(False)

        self.resume_button.setEnabled(False)

        self.stop_button.setEnabled(False)

    def update_anomaly_table(self, reports):

        anomaly_reports = [
            report
            for report in reports
            if report.anomaly
        ]

        self.anomaly_table.clearContents()

        if not anomaly_reports:

            self.anomaly_table.setRowCount(1)

            self.anomaly_table.setSpan(
                0,
                0,
                1,
                5
            )

            item = QTableWidgetItem(
                "No anomalies detected."
            )

            item.setTextAlignment(
                Qt.AlignmentFlag.AlignHCenter |
                Qt.AlignmentFlag.AlignVCenter
            )
            

            self.anomaly_table.setItem(
                0,
                0,
                item
            )

            return

        self.anomaly_table.setRowCount(
            len(anomaly_reports)
        )

        for row, report in enumerate(anomaly_reports):

            camera = QTableWidgetItem(
                str(report.camera)
            )

            expected = QTableWidgetItem(
                f"{report.expected_mb_per_min:.2f}"
            )

            actual = QTableWidgetItem(
                f"{report.actual_mb_per_min:.2f}"
            )

            deviation = QTableWidgetItem(
                f"{report.deviation_percent:.2f}%"
            )

            cause = QTableWidgetItem(
                report.possible_cause
            )

            cause.setToolTip(
                report.possible_cause
            )

            expected.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            actual.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            deviation.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            deviation.setBackground(
                QColor(255, 220, 220)
            )

            self.anomaly_table.setItem(
                row,
                0,
                camera
            )

            self.anomaly_table.setItem(
                row,
                1,
                expected
            )

            self.anomaly_table.setItem(
                row,
                2,
                actual
            )

            self.anomaly_table.setItem(
                row,
                3,
                deviation
            )

            self.anomaly_table.setItem(
                row,
                4,
                cause
            )

        header = self.anomaly_table.horizontalHeader()

        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            4,
            QHeaderView.ResizeMode.Stretch
        )

    def update_gap_analysis(
        self,
        gap_statistics
    ):

        #
        # Camera Summary
        #

        reports = gap_statistics["camera_reports"]

        self.camera_gap_table.setRowCount(
            len(reports)
        )

        for row, report in enumerate(reports):

            self.camera_gap_table.setItem(
                row,
                0,
                QTableWidgetItem(report.camera)
            )

            gap_count = QTableWidgetItem(
                str(report.gap_count)
            )

            gap_count.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            self.camera_gap_table.setItem(
                row,
                1,
                gap_count
            )

            missing_time = QTableWidgetItem(
                format_duration(
                    report.total_gap_duration_seconds
                )
            )

            missing_time.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            self.camera_gap_table.setItem(
                row,
                2,
                missing_time
            )

            cause = QTableWidgetItem(
                report.likely_cause
            )

            cause.setToolTip(
                report.likely_cause
            )

            self.camera_gap_table.setItem(
                row,
                3,
                cause
            )

        #
        # Hour Distribution
        #

        hour_distribution = gap_statistics[
            "hour_distribution"
        ]

        self.hour_gap_table.setRowCount(
            len(hour_distribution)
        )

        for row, (hour, count) in enumerate(
            sorted(hour_distribution.items())
        ):

            self.hour_gap_table.setItem(
                row,
                0,
                QTableWidgetItem(
                    f"{hour:02d}:00"
                )
            )

            self.hour_gap_table.setItem(
                row,
                1,
                QTableWidgetItem(str(count))
            )

        #
        # Day Distribution
        #

        day_distribution = gap_statistics[
            "day_distribution"
        ]

        self.day_gap_table.setRowCount(
            len(day_distribution)
        )

        for row, (day, count) in enumerate(
            sorted(day_distribution.items())
        ):

            self.day_gap_table.setItem(
                row,
                0,
                QTableWidgetItem(
                    str(day)
                )
            )

            self.day_gap_table.setItem(
                row,
                1,
                QTableWidgetItem(str(count))
            )

    def update_camera_health(
        self,
        camera_health
    ):

        self.camera_health_table.setRowCount(
            len(camera_health)
        )

        for row, report in enumerate(camera_health):

            self.camera_health_table.setItem(
                row,
                0,
                QTableWidgetItem(
                    report.camera
                )
            )

            self.camera_health_table.setItem(
                row,
                1,
                QTableWidgetItem(
                    str(report.health_score)
                )
            )

            status_item = QTableWidgetItem(
                report.status
            )

            if report.status == "Excellent":

                status_item.setForeground(
                    QColor("darkgreen")
                )

            elif report.status == "Good":

                status_item.setForeground(
                    QColor("green")
                )

            elif report.status == "Warning":

                status_item.setForeground(
                    QColor("orange")
                )

            elif report.status == "Poor":

                status_item.setForeground(
                    QColor("darkorange")
                )

            else:

                status_item.setForeground(
                    QColor("red")
                )

            self.camera_health_table.setItem(
                row,
                2,
                status_item
            )

    def update_motion_activity(
        self,
        motion_activity
    ):

        self.motion_activity_table.setRowCount(
            len(motion_activity)
        )

        for row, report in enumerate(motion_activity):

            self.motion_activity_table.setItem(
                row,
                0,
                QTableWidgetItem(
                    report.camera
                )
            )

            self.motion_activity_table.setItem(
                row,
                1,
                QTableWidgetItem(
                    f"{report.motion_index:.2f}"
                )
            )

            category_item = QTableWidgetItem(
                report.category
            )

            if report.category == "Very Low":

                category_item.setForeground(
                    QColor("blue")
                )

            elif report.category == "Low":

                category_item.setForeground(
                    QColor("darkcyan")
                )

            elif report.category == "Normal":

                category_item.setForeground(
                    QColor("green")
                )

            elif report.category == "High":

                category_item.setForeground(
                    QColor("orange")
                )

            else:

                category_item.setForeground(
                    QColor("red")
                )

            self.motion_activity_table.setItem(
                row,
                2,
                category_item
            )

            interpretation_item = QTableWidgetItem(
                report.interpretation
            )

            interpretation_item.setToolTip(
                report.interpretation
            )

            self.motion_activity_table.setItem(
                row,
                3,
                interpretation_item
            )

        self.motion_activity_table.resizeRowsToContents()

    def update_storage_forecast(
        self,
        report
    ):

        self.daily_growth_label.setText(

            f"Daily Growth : "
            f"{report.daily_growth_mb:.2f} MB/day"

        )

        self.weekly_growth_label.setText(

            f"Weekly Growth : "
            f"{report.weekly_growth_mb:.2f} MB"

        )

        self.monthly_growth_label.setText(

            f"Monthly Growth : "
            f"{report.monthly_growth_mb:.2f} MB"

        )

        self.predicted_7_label.setText(

            f"7-Day Forecast : "
            f"{report.predicted_7_day_mb:.2f} MB"

        )

        self.predicted_30_label.setText(

            f"30-Day Forecast : "
            f"{report.predicted_30_day_mb:.2f} MB"

        )

        if report.estimated_retention_days >= 365:

            value = (
                f"{report.estimated_retention_days / 365:.1f} Years"
            )

        else:

            value = (
                f"{report.estimated_retention_days:.2f} Days"
            )

        self.retention_label.setText(

            f"Retention : {value}"

        )

        self.growth_status_label.setText(
            f"Status : {report.growth_status}"
        )

        if report.growth_status == "Normal":

            self.growth_status_label.setStyleSheet(
                "color: green;"
            )

        elif report.growth_status == "High":

            self.growth_status_label.setStyleSheet(
                "color: orange;"
            )

        elif report.growth_status == "Critical":

            self.growth_status_label.setStyleSheet(
                "color: red;"
            )

        else:

            self.growth_status_label.setStyleSheet(
                ""
            )

    def update_camera_utilization(
        self,
        report
    ):

        #
        # Most Active
        #

        most_active = report["most_active"]

        self.most_active_table.setRowCount(
            len(most_active)
        )

        for row, camera in enumerate(
            most_active
        ):

            self.most_active_table.setItem(
                row,
                0,
                QTableWidgetItem(
                    str(camera.camera)
                )
            )

            self.most_active_table.setItem(
                row,
                1,
                QTableWidgetItem(
                    f"{camera.utilization_score:.2f}"
                )
            )

            self.most_active_table.setItem(
                row,
                2,
                QTableWidgetItem(
                    f"{camera.motion_index:.2f}"
                )
            )

            self.most_active_table.setItem(
                row,
                3,
                QTableWidgetItem(
                    f"{camera.storage_mb:.2f}"
                )
            )

            self.most_active_table.setItem(
                row,
                4,
                QTableWidgetItem(
                    f"{camera.daily_recording_volume_minutes:.2f}"
                )
            )

        #
        # Least Active
        #

        least_active = report["least_active"]

        self.least_active_table.setRowCount(
            len(least_active)
        )

        for row, camera in enumerate(
            least_active
        ):

            self.least_active_table.setItem(
                row,
                0,
                QTableWidgetItem(
                    str(camera.camera)
                )
            )

            self.least_active_table.setItem(
                row,
                1,
                QTableWidgetItem(
                    f"{camera.utilization_score:.2f}"
                )
            )

            self.least_active_table.setItem(
                row,
                2,
                QTableWidgetItem(
                    f"{camera.motion_index:.2f}"
                )
            )

            self.least_active_table.setItem(
                row,
                3,
                QTableWidgetItem(
                    f"{camera.storage_mb:.2f}"
                )
            )

            self.least_active_table.setItem(
                row,
                4,
                QTableWidgetItem(
                    f"{camera.daily_recording_volume_minutes:.2f}"
                )
            )

    def update_duration_consistency(
        self,
        reports
    ):

        self.duration_table.setRowCount(
            len(reports)
        )

        for row, report in enumerate(reports):

            #
            # Display only the recording time
            #

            time = (
                report.file_name
                .split("_", 1)[1]
                .replace(".mp4", "")
                .replace("-", ":")
            )

            self.duration_table.setItem(
                row,
                0,
                QTableWidgetItem(
                    str(report.camera)
                )
            )

            self.duration_table.setItem(
                row,
                1,
                QTableWidgetItem(
                    time
                )
            )

            self.duration_table.setItem(
                row,
                2,
                QTableWidgetItem(
                    f"{report.actual_duration_seconds:.2f} s"
                )
            )

            status_item = QTableWidgetItem(
                report.status
            )

            if report.status == "Normal":

                status_item.setBackground(
                    QColor(200, 255, 200)
                )

                status_item.setForeground(
                    QColor("black")
                )

            elif report.status == "Too Short":

                status_item.setBackground(
                    QColor(255, 220, 180)
                )

                status_item.setForeground(
                    QColor("black")
                )

            elif report.status == "Too Long":

                status_item.setBackground(
                    QColor(255, 220, 180)
                )

                status_item.setForeground(
                    QColor("black")
                )

            else:

                status_item.setBackground(
                    QColor(255, 180, 180)
                )

                status_item.setForeground(
                    QColor("black")
                )

            self.duration_table.setItem(
                row,
                3,
                status_item
            )

            cause_item = QTableWidgetItem(
                report.possible_cause
            )

            cause_item.setToolTip(
                report.possible_cause
            )

            self.duration_table.setItem(
                row,
                4,
                cause_item
            )
        self.duration_table.resizeRowsToContents()

    def analysis_error(self, message):

        self.status_label.setText(
            "Status : Error"
        )

        self.start_button.setEnabled(True)

        self.pause_button.setEnabled(False)

        self.resume_button.setEnabled(False)

        self.stop_button.setEnabled(False)

        logger.error(message)

    def update_dashboard(self):

        try:

            db = get_database()

            stats = db.get_dashboard_statistics()

            db.close()

            self.recordings_label.setText(
                f"Total Recordings : {stats['recordings']}"
            )

            self.storage_label.setText(
                f"Total Storage : {format_size(stats['storage'])}"
            )

            self.duration_label.setText(
                f"Total Duration : {format_duration(stats['duration'])}"
            )

            self.cameras_label.setText(
                f"Total Cameras : {stats['cameras']}"
            )

            self.dates_label.setText(
                f"Total Dates : {stats['dates']}"
            )

            self.gaps_label.setText(
                f"Total Gaps : {stats['gaps']}"
            )

            self.load_dates()

        except Exception:

            self.status_label.setText(
                "Status : Unable to connect to database."
            )

    def load_dates(self):

        db = get_database()

        dates = db.get_dates()

        db.close()

        self.date_combo.clear()

        for date in dates:

            self.date_combo.addItem(
                str(date)
            )

    def load_cameras(self):

        date = self.date_combo.currentText()

        if not date:
            return

        db = get_database()

        cameras = db.get_cameras(date)

        db.close()

        self.camera_combo.clear()

        for camera in cameras:

            self.camera_combo.addItem(
                str(camera)
            )

    def load_statistics(self):

        date = self.date_combo.currentText()

        camera = self.camera_combo.currentText()

        if not date or not camera:

            return

        db = get_database()

        stats = db.get_camera_statistics(
            date,
            camera
        )

        missing = db.get_missing_duration(
            date,
            camera
        )

        gaps = db.get_gap_list(
            date,
            camera
        )

        db.close()

        self.query_recordings.setText(
            f"Recordings : {stats['recordings']}"
        )

        self.query_duration.setText(
            f"Duration : {format_duration(stats['duration'])}"
        )

        self.query_storage.setText(
            f"Storage : {format_size(stats['storage'])}"
        )

        self.query_missing.setText(
            f"Missing Duration : {format_duration(missing)}"
        )

        self.gap_list.clear()

        for gap in gaps:

            start = gap[0].strftime("%H:%M:%S")

            end = gap[1].strftime("%H:%M:%S")

            duration = format_duration(
                gap[2]
            )

            self.gap_list.addItem(

                f"{start} → {end} ({duration})"

            )

    def start_monitoring(self, folder):

        if self.monitor:

            self.monitor.stop()

        self.monitor = FolderMonitor(

            folder,

            self.handle_new_recording

        )

        self.monitor.start()

    def handle_new_recording(
        self,
        recording
    ):

        try:

            metadata = run_live_analysis(
                recording
            )

            if metadata:

                logger.info(
                    f"New recording processed: {metadata['file_name']}"
                )

                self.update_dashboard()

        except Exception as e:

            logger.exception(
                f"Live analysis failed for {recording['file_name']}"
            )

    def create_analysis_summary_section(self):

        summary_group = QGroupBox("Analysis Summary")

        summary_layout = QVBoxLayout()

        self.files_found_summary = QLabel(
            "Files Found : 0"
        )

        self.files_processed_summary = QLabel(
            "Files Processed : 0"
        )

        self.already_processed_summary = QLabel(
            "Already Processed : 0"
        )

        self.zero_byte_summary = QLabel(
            "Zero-byte Files : 0"
        )

        self.metadata_errors_summary = QLabel(
            "Metadata Errors : 0"
        )

        self.size_anomalies_summary = QLabel(
            "Size Anomalies : 0"
        )

        summary_layout.addWidget(self.files_found_summary)
        summary_layout.addWidget(self.files_processed_summary)
        summary_layout.addWidget(self.already_processed_summary)

        summary_layout.addSpacing(10)

        summary_layout.addWidget(self.zero_byte_summary)
        summary_layout.addWidget(self.metadata_errors_summary)

        summary_layout.addSpacing(10)

        summary_layout.addWidget(self.size_anomalies_summary)

        summary_group.setLayout(
            summary_layout
        )

        summary_group.setEnabled(False)

        self.analysis_summary_group = summary_group

        self.top_layout.addWidget(
            summary_group
        )