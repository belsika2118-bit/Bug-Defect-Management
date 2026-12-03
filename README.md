# BugTrack - Defect Management System

BugTrack is a lightweight Flask web application for reporting and tracking software defects. It stores bug reports in SQLite and provides a dashboard for monitoring their status.

## Features

- Submit bug reports with descriptions, reproduction steps, expected and actual results
- Set severity and priority
- Track defects through statuses: New, Assigned, Open, Fixed, Retest, Closed, Reopened, Rejected, and Duplicate
- Detect duplicate reports by matching titles (case-insensitive)
- View total, open, closed, and duplicate bug counts
- Track how many times a closed bug has been reopened
- Update defect statuses or delete reports

## Requirements

- Python 3
- Flask (listed in `BugTrack\requirements.txt`)

## Setup and run

From the project root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r BugTrack\requirements.txt
Set-Location BugTrack
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser. The SQLite database is `BugTrack\bugtrack.db`; the application creates its bug table when it starts.

## Project structure

```text
BugTrack/
├── app.py
├── bugtrack.db
├── requirements.txt
└── templates/
    └── index.html
```

The application currently runs with Flask's development server and debug mode enabled. Use a production WSGI server and disable debug mode before deploying it publicly.
