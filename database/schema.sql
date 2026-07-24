-- ============================================
-- CCTV Recording Analysis Database Schema
-- PostgreSQL
-- ============================================

-- Drop existing tables if they exist
DROP TABLE IF EXISTS processing_status;
DROP TABLE IF EXISTS gaps;
DROP TABLE IF EXISTS recordings;

-- ============================================
-- Recordings Table
-- ============================================

CREATE TABLE recordings (

    id SERIAL PRIMARY KEY,

    recording_date DATE NOT NULL,

    camera_id VARCHAR(50) NOT NULL,

    file_name TEXT NOT NULL,

    full_path TEXT UNIQUE NOT NULL,

    file_size BIGINT NOT NULL,

    start_timestamp TIMESTAMP NOT NULL,

    end_timestamp TIMESTAMP NOT NULL,

    duration DOUBLE PRECISION NOT NULL,

    codec VARCHAR(100),

    resolution VARCHAR(50),

    fps DOUBLE PRECISION,

    bitrate BIGINT

);

-- ============================================
-- Recording Gaps Table
-- ============================================

CREATE TABLE gaps (

    id SERIAL PRIMARY KEY,

    recording_date DATE NOT NULL,

    camera_id VARCHAR(50) NOT NULL,

    gap_start TIMESTAMP NOT NULL,

    gap_end TIMESTAMP NOT NULL,

    gap_duration DOUBLE PRECISION NOT NULL,

    constraint unique_gap
    UNIQUE (
        camera_id,
        gap_start,
        gap_end
    )

);

-- ============================================
-- Processing Status Table
-- ============================================

CREATE TABLE processing_status (

    id SERIAL PRIMARY KEY,

    last_scanned_folder TEXT,

    last_processed_file TEXT,

    last_scan_timestamp TIMESTAMP

);

-- ============================================
-- Performance Indexes
-- ============================================

CREATE INDEX idx_recordings_date
ON recordings(recording_date);

CREATE INDEX idx_recordings_camera
ON recordings(camera_id);

CREATE INDEX idx_recordings_date_camera
ON recordings(
    recording_date,
    camera_id
);

CREATE INDEX idx_gaps_date
ON gaps(recording_date);

CREATE INDEX idx_gaps_camera
ON gaps(camera_id);

CREATE INDEX idx_gaps_date_camera
ON gaps(
    recording_date,
    camera_id
);