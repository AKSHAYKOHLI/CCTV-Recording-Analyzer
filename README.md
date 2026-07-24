# CCTV Recording Analyzer

A desktop application developed using **Python**, **PyQt6**, and **PostgreSQL** for automated CCTV recording analysis.

The application scans CCTV recording folders, extracts recording metadata using **ffprobe**, detects missing recording intervals, stores results in a PostgreSQL database, and presents comprehensive statistics and intelligent analytics through an interactive graphical user interface.

---

![Dashboard](images/dashboard.png)

---

## Application Preview

The following screenshots demonstrate the application's interface, dashboard, query panel, and intelligent analytics modules.

---

# Screenshots

## Database & Analysis Summary

![Summary Panel](images/summary-panel.png)

---

## Query Panel

![Query Panel](images/query-panel.png)

---

## Analytics Overview

![Analytics Overview](images/analytics-overview.png)

---

## Motion Activity & Storage Forecast

![Motion Activity & Storage Forecast](images/motion-storage.png)

---

## Camera Utilization & Duration Consistency

![Camera Utilization & Duration Consistency](images/utilization-consistency.png)

---

# Features

## Recording Analysis

- Scan CCTV recordings from a configurable root directory
- Automatically traverse date-wise and camera-wise folders
- Extract recording metadata
- Calculate recording duration
- Calculate storage usage

## Gap Detection

- Detect missing recording intervals
- Calculate missing recording duration
- Generate camera-wise gap reports
- Generate date-wise gap reports

## Dashboard

- Total recordings
- Total storage
- Total recording duration
- Number of cameras
- Number of recording dates
- Total recording gaps

## Intelligent Analytics

- Duration Consistency Report
- Storage Size Anomaly Report
- Gap Analysis
- Camera Health Assessment
- Motion Activity Estimation
- Storage Growth Forecast

## Database Features

- PostgreSQL backend
- Duplicate recording prevention
- Gap storage
- Processing status tracking
- Query-based statistics retrieval

---

# Technologies Used

- Python 3
- PyQt6
- PostgreSQL
- psycopg2
- ffprobe (FFmpeg)

---

# Project Structure

```text
CCTV Project
│
├── analyzer/
├── config/
├── database/
│   └── schema.sql
├── tools/
├── ui/
├── utils/
│
├── app.py
├── config.ini
├── requirements.txt
└── CCTV Analyzer.spec
```

---

# Installation

## 1. Clone the repository

```bash
git clone https://github.com/AKSHAYKOHLI/CCTV-Recording-Analyzer.git
```

## 2. Install dependencies

```bash
pip install -r requirements.txt
```

## 3. Install PostgreSQL

Create a database:

```sql
CREATE DATABASE cctv_analysis;
```

Execute:

```
database/schema.sql
```

to create the required tables.

## 4. Configure the application

Edit

```
config.ini
```

and enter your PostgreSQL credentials.

## 5. Run the application

```bash
python app.py
```

---

# Recording Folder Structure

```text
RecordingRoot/
│
├── 01-06-2026/
│   ├── 1/
│   ├── 2/
│   └── 90/
│
├── 02-06-2026/
│   ├── 1/
│   └── 90/
│       ├── 2026-06-01_00-00-09.mp4
│       ├── 2026-06-01_00-02-09.mp4
│       └── ...
```

---

# Application Workflow

1. Select the Recording Root Folder.
2. Start the analysis.
3. Metadata is extracted from each recording.
4. Recording gaps are detected.
5. Statistics are stored in PostgreSQL.
6. Dashboard and intelligent analytics are generated automatically.

---

# Future Improvements

- Export reports to PDF
- Export reports to Excel
- Interactive charts
- Live CCTV monitoring
- Scheduled automatic analysis

---

# Author

**Akshay Kohli**

MIT Manipal

GitHub: **https://github.com/AKSHAYKOHLI**