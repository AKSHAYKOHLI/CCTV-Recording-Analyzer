from dataclasses import dataclass


@dataclass(frozen=True)
class RecordingConfiguration:

    codec: str

    resolution: str

    fps: float

    bitrate_bps: int


@dataclass
class SizeAnomalyReport:

    configuration: RecordingConfiguration

    camera: str

    expected_mb_per_min: float

    actual_mb_per_min: float

    deviation_percent: float

    anomaly: bool

    possible_cause: str

@dataclass
class CameraStatistics:

    camera: str

    total_size_bytes: int

    total_duration_seconds: float

    avg_size_mb_per_min: float

@dataclass
class GapHeatmapReport:

    camera: str

    gap_count: int

    total_gap_duration_seconds: float

    likely_cause: str

@dataclass
class CameraHealthReport:

    camera: str

    health_score: int

    status: str

@dataclass
class MotionActivityReport:

    camera: str

    motion_index: float

    category: str

    interpretation: str

@dataclass
class StorageForecastReport:

    daily_growth_mb: float

    weekly_growth_mb: float

    monthly_growth_mb: float

    predicted_7_day_mb: float

    predicted_30_day_mb: float

    estimated_retention_days: float

    growth_status: str

@dataclass
class CameraUtilizationReport:

    camera: int

    daily_recording_volume_minutes: float

    storage_mb: float

    motion_index: float

    utilization_score: float

@dataclass
class DurationConsistencyReport:

    camera: int

    file_name: str

    expected_duration_seconds: float

    actual_duration_seconds: float

    deviation_seconds: float

    status: str

    possible_cause: str