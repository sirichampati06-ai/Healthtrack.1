# HealthTrack — Patient Symptom Tracking & Health Insights

HealthTrack is a full-stack web application built for the AidenAI AI/ML Intern Build Round. It helps patients record daily symptoms, rate severity on a 1–10 scale, review their chronological symptom history, and visualize 30-day daily average severity trends.

> **Disclaimer:** HealthTrack is a local demonstration prototype. It does not provide medical diagnoses, treatment recommendations, or HIPAA-compliant storage. Use fictional patient data only.

## Problem Statement

Patients often struggle to recall how their symptoms changed over days or weeks when speaking with a healthcare provider. HealthTrack provides a simple, structured log and trend chart so patients can track self-reported symptoms consistently over time.

## Main Features

- **Patient Selection:** Switch between existing patients (loaded from `/api/patients`) or enter a new patient ID manually.
- **Symptom Logging:** Submit a symptom description (1–500 characters) and severity rating (integer 1–10) with live character count and loading/error/success feedback.
- **Summary Cards:** View all-time total logs, average severity, latest severity, and distinct tracked days for the selected patient.
- **30-Day Severity Trend Chart:** Interactive Recharts line chart showing daily average severity over the last 30 UTC calendar days (omitting days without records rather than treating them as zero).
- **Symptom History Table:** Displays date/time, symptom description, numeric severity, and visual category (`Low` 1–3, `Moderate` 4–6, `High` 7–10) sorted oldest-to-newest so the latest entries appear at the bottom.

## Technology Stack

- **Frontend:** React 19, Vite, JavaScript, CSS, Recharts, Lucide React
- **Backend:** Python, FastAPI, Pydantic v2, SQLAlchemy, SQLite, Uvicorn
- **Testing:** Pytest, FastAPI `TestClient`, HTTPX, Node.js `node:test`, ESLint

## Application Architecture

```text
React + Vite Frontend (http://localhost:5173)
        │  fetch() JSON over HTTP (CORS restricted to localhost/127.0.0.1:5173)
        ▼
FastAPI Backend (http://localhost:8000)
  ├── schemas.py   (Pydantic v2 strict validation & UTC ISO serialization)
  ├── crud.py      (Parameterized SQLAlchemy queries & 30-day trend aggregation)
  └── models.py    (SymptomLog table with severity CHECK constraint & index)
        │
        ▼
SQLite Database (backend/healthtrack.db)
```

## Project Folder Structure

```text
Healthtrack/
├── .gitignore
├── README.md
├── backend/
│   ├── crud.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── requirements.txt
│   ├── schemas.py
│   ├── seed_demo.py
│   └── tests/
│       └── test_api.py
└── frontend/
    ├── .gitignore
    ├── eslint.config.js
    ├── index.html
    ├── package-lock.json
    ├── package.json
    ├── vite.config.js
    ├── public/
    │   └── favicon.svg
    └── src/
        ├── App.css
        ├── App.jsx
        ├── api.js
        ├── api.test.js
        ├── index.css
        ├── main.jsx
        └── components/
            ├── SeverityChart.jsx
            ├── SummaryCards.jsx
            ├── SymptomForm.jsx
            └── SymptomTable.jsx
```

## Prerequisites

- Python 3.10+ (tested on Python 3.14.0)
- Node.js 20+ and npm (tested on Node v26.13.1, npm 11.20.0)

## Setup & Run Instructions (Windows PowerShell)

### 1. Backend Setup

```powershell
cd backend
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m uvicorn main:app --reload
```

- Backend API: `http://localhost:8000`
- Interactive Swagger Docs: `http://localhost:8000/docs`

### 2. Seed Demo Data (Optional, Idempotent)

Run from `backend/` to populate fictional multi-day records without overwriting existing data:

```powershell
cd backend
.\venv\Scripts\python.exe seed_demo.py
```

**Available Demo Patient IDs:**
- `DEMO001` — 5+ fictional symptom records across multiple days with varying severity.
- `DEMO002` — 6 fictional symptom records across multiple days, including two records on the same day.

### 3. Frontend Setup

Open a second PowerShell terminal:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

*(If PowerShell execution policy allows `.ps1` scripts on your machine, `npm install` and `npm run dev` also work; otherwise use `npm.cmd` or Command Prompt.)*

- Frontend URL: `http://localhost:5173`

## API Endpoint Reference

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/` | Health check (`{"message": "HealthTrack API is running"}`) |
| `GET` | `/api/patients` | List distinct patient IDs sorted ascending |
| `POST` | `/api/symptoms` | Create a new symptom record (returns HTTP `201`) |
| `GET` | `/api/symptoms/{patient_id}` | Get patient history sorted by `timestamp ASC, id ASC` |
| `GET` | `/api/trends/{patient_id}` | Get daily average severity for the last 30 UTC days |

### Example Request & Response

**Request (`POST /api/symptoms`):**

```json
{
  "patient_id": "DEMO001",
  "description": "Mild headache in the afternoon",
  "severity": 4
}
```

**Response (`201 Created`):**

```json
{
  "message": "Symptom logged successfully",
  "log": {
    "patient_id": "DEMO001",
    "description": "Mild headache in the afternoon",
    "severity": 4,
    "id": 1,
    "timestamp": "2026-11-28T10:00:00+00:00"
  }
}
```

## Testing & Verification Commands

### Backend Tests (Isolated In-Memory & Temporary SQLite DBs)

```powershell
cd backend
.\venv\Scripts\python.exe -m pytest -v
```

### Frontend Tests, Lint, and Production Build

```powershell
cd frontend
npm.cmd test
npm.cmd run lint
npm.cmd run build
```

## Key Technical Decisions

- **Validation & Error Handling:** `SymptomCreate` uses Pydantic `ConfigDict(str_strip_whitespace=True)` and `strict=True` on `severity: int` so whitespace-only descriptions, decimals (`5.5`), strings (`"5"`), booleans (`true`/`false`), and out-of-range values (`< 1` or `> 10`) are rejected with HTTP `422`. SQLite also enforces `CHECK (severity >= 1 AND severity <= 10)`. Failed writes roll back, and all endpoints catch `SQLAlchemyError` to return safe HTTP `500` messages without leaking stack traces.
- **Database Persistence:** `database.py` resolves `healthtrack.db` using `Path(__file__).resolve().parent`, so data persists regardless of the terminal's working directory.
- **Severity Trend Calculation:** `crud.get_severity_trends` computes a 30-day UTC window (`today - 29 days` through `today`), groups by `DATE(timestamp)`, rounds averages to 2 decimal places, sorts chronologically, and omits days with no records instead of plotting zero.
- **Frontend Stale-Request & Refresh Safety:** `App.jsx` tracks a monotonic request sequence (`requestSeqRef`) and `loadedPatientId` so slow responses from a previous patient cannot overwrite the active patient, and a failed refresh after a successful save keeps existing data and offers a **Retry refresh** button.

## Security Considerations & Current Limitations

- **Prototype Scope:** Patient ID selection is for demonstration filtering only—it is **not** authentication or authorization.
- **Production Requirements:** A production healthcare system would require user authentication, role-based authorization, HTTPS/TLS, encrypted storage at rest, audit logging, and regulatory compliance (e.g., HIPAA).
- **Current Limitations:** Single local SQLite database, no user accounts, and no automated browser E2E suite (Playwright/Cypress) included.

## Future Improvements

- Add user authentication and session management.
- Add symptom editing/deletion and CSV/PDF export for doctor visits.
- Add React Testing Library / Playwright end-to-end UI tests.

## AI Usage Disclosure

AI tools (**ChatGPT** and **Antigravity**) were used during this project for planning, initial implementation assistance, code review, debugging, refactoring, test expansion, and documentation drafting. Automated test runs, lint checks, and production builds reported during finalization were executed by the Antigravity agent in the workspace; manual browser walkthroughs and final submission checks are performed by the author.
