# HealthTrack — Patient Symptom Tracking and Health Insights

HealthTrack is a full-stack web application built for the **AidenAI AI/ML Intern Build Round**. It helps patients record daily symptoms, rate severity on a 1–10 scale, review their chronological symptom history, and visualize 30-day daily average severity trends to support clearer conversations with healthcare providers.

> **Disclaimer:** HealthTrack is a local demonstration prototype. It does not provide medical diagnoses, treatment recommendations, or HIPAA-compliant storage. Use fictional patient data only.

---

## Problem Statement

Patients often struggle to recall how their symptoms changed over days or weeks when speaking with a doctor. HealthTrack provides a simple, organized way to log self-reported symptoms with timestamps and severity ratings so patients can review their history and spot patterns over time.

---

## Main Features

- **Patient-Specific Symptom Logging:** Record a symptom description (1–500 characters) and integer severity (1–10) for a specific patient ID.
- **Persistent SQLite Storage:** Symptom records persist across backend restarts in a local SQLite database.
- **Patient Selection:** Choose an existing patient ID from `/api/patients` or enter a new patient ID manually; the list updates automatically after a new patient's first submission.
- **Chronological Symptom History:** View date/time, symptom description, numeric severity, and visual category (`Low` 1–3, `Moderate` 4–6, `High` 7–10) sorted oldest-to-newest so the latest entries appear at the bottom.
- **Summary Statistics:** View all-time total logs, average severity, latest severity, and distinct tracked days for the active patient.
- **Daily Average Severity Visualization:** Interactive Recharts line chart showing daily average severity over the last 30 UTC calendar days.
- **Input Validation & Error Handling:** Strict server-side Pydantic validation, database `CHECK` constraints, duplicate-submit prevention, form preservation on failed submissions, stale-response protection when switching patients, and a **Retry refresh** option if saving succeeds but refreshing fails.
- **Demonstration Data & Automated Tests:** Idempotent demo seeder (`DEMO001`, `DEMO002`), 29 backend Pytest tests, and 5 frontend API unit tests.

---

## Assignment Requirement Coverage

| Assignment Requirement | Implementation | Relevant Files | Verification Status |
| --- | --- | --- | --- |
| **1. Persistent Data Model** | `SymptomLog` table with `id`, `patient_id`, `description`, `severity` (1–10 `CHECK`), `timestamp` (UTC), and index | `backend/models.py`, `backend/database.py` | Verified via Pytest (`test_file_backed_database_persistence`, `test_database_check_constraint_enforced`) |
| **2. Symptom Submission API** | `POST /api/symptoms` with strict Pydantic validation, HTTP `201`, rollback on DB errors | `backend/schemas.py`, `backend/main.py`, `backend/crud.py` | Verified via Pytest (`test_create_symptom`, boundary tests, 17 `test_invalid_input` cases) |
| **3. Patient-Specific History** | `GET /api/symptoms/{patient_id}` filtered by `patient_id`, sorted `timestamp ASC, id ASC` | `backend/crud.py`, `backend/main.py` | Verified via Pytest (`test_five_logs_sorted_and_tiebreaker`, `test_patient_isolation_and_listing`, `test_empty_history_and_trends`) |
| **4. Frontend Interface** | Responsive React dashboard with patient selector, form, summary cards, and oldest-to-newest table | `frontend/src/App.jsx`, `frontend/src/components/*` | Verified via ESLint, Vite production build, and source inspection (manual browser walkthrough by user) |
| **5. Error Handling** | User-friendly alerts, form preservation on failure, disabled submit while saving, stale-request guard, retry refresh | `frontend/src/App.jsx`, `frontend/src/api.js`, `frontend/src/components/SymptomForm.jsx` | Verified via `frontend/src/api.test.js` (network & 422 errors) and source inspection |
| **6. Severity Trend Visualization (Optional)** | `GET /api/trends/{patient_id}` + Recharts `LineChart` (0–10 scale, 30-day UTC window, omits missing days) | `backend/crud.py`, `frontend/src/components/SeverityChart.jsx` | Verified via Pytest (`test_average_severity_multiple_days_and_missing_days`, `test_thirty_day_window_boundaries`) |

---

## Technology Stack

- **Frontend:** React 19, Vite, JavaScript, CSS, Recharts, Lucide React
- **Backend:** Python, FastAPI, Pydantic v2, SQLAlchemy, Uvicorn
- **Database:** SQLite
- **Testing & Linting:** Pytest, FastAPI `TestClient`, HTTPX, Node.js `node:test`, ESLint
- **Version Control:** Git, GitHub

---

## Application Architecture

```text
Patient (Browser)
   │
   ▼
React + Vite Frontend (http://localhost:5173)
   │  fetch() JSON over HTTP (CORS restricted to localhost/127.0.0.1:5173)
   ▼
FastAPI REST API (http://localhost:8000)
   ├── schemas.py  ──► Pydantic v2 strict validation & UTC ISO serialization
   ├── crud.py     ──► Parameterized SQLAlchemy queries & 30-day trend aggregation
   └── models.py   ──► SymptomLog ORM model with CHECK constraint & index
   │
   ▼
SQLite Database (backend/healthtrack.db)
```

When a patient submits a symptom, React sends a `POST /api/symptoms` request via `api.js`. FastAPI validates the JSON body with `SymptomCreate`, inserts a `SymptomLog` row via `crud.create_symptom`, and returns HTTP `201`. The frontend then refreshes `/api/symptoms/{patient_id}` and `/api/trends/{patient_id}` to update the summary cards, chart, and history table.

---

## Project Structure

```text
Healthtrack.1/
├── .gitignore                        # Excludes venv, node_modules, dist, .env, and *.db files
├── README.md                         # Project documentation and setup guide
├── backend/
│   ├── crud.py                       # Database create, patient listing, history, and trend queries
│   ├── database.py                   # SQLite engine (path relative to file) and SessionLocal
│   ├── main.py                       # FastAPI app, lifespan table init, CORS, and API routes
│   ├── models.py                     # SymptomLog SQLAlchemy model and constraints
│   ├── requirements.txt              # Pinned Python dependencies
│   ├── schemas.py                    # Pydantic validation and serialization schemas
│   ├── seed_demo.py                  # Idempotent fictional demo data seeder
│   └── tests/
│       └── test_api.py               # 29 Pytest API and persistence tests (isolated DBs)
└── frontend/
    ├── .gitignore                    # Frontend-specific ignore rules
    ├── eslint.config.js              # ESLint configuration
    ├── index.html                    # HTML entry point and HealthTrack page title
    ├── package-lock.json             # Locked npm dependency tree
    ├── package.json                  # Frontend dependencies and scripts (dev, build, lint, test)
    ├── vite.config.js                # Vite configuration
    ├── public/
    │   └── favicon.svg               # Custom teal HealthTrack SVG favicon
    └── src/
        ├── App.css                   # Responsive dashboard layout and severity badge styles
        ├── App.jsx                   # Main dashboard state, patient switching, and error handling
        ├── api.js                    # Fetch wrapper for backend REST endpoints
        ├── api.test.js               # 5 unit tests for API client and error parsing
        ├── index.css                 # Global font and base styles
        ├── main.jsx                  # React root mount
        └── components/
            ├── SeverityChart.jsx     # 30-day UTC daily average severity Recharts line chart
            ├── SummaryCards.jsx      # All-time summary metric cards
            ├── SymptomForm.jsx       # Symptom description input, char counter, and 1-10 slider
            └── SymptomTable.jsx      # Oldest-to-newest symptom history table
```

---

## Prerequisites

- **Python** 3.10+ (tested on Python 3.14.0)
- **Node.js** `20.19.0+` or `22.12.0+` (required by Vite `8.4.0`) and **npm** (tested on Node v26.13.1, npm 11.20.0)
- **Git**

---

## Installation and Setup (Windows PowerShell)

The backend and frontend run in **two separate terminals**.

### 1. Clone the Repository

```powershell
git clone https://github.com/sirichampati06-ai/Healthtrack.1.git
cd Healthtrack.1
```

### 2. Backend Setup (Terminal 1)

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python seed_demo.py
uvicorn main:app --reload
```

*(If PowerShell's script execution policy blocks `Activate.ps1`, you can run commands directly with `.\venv\Scripts\python.exe -m pip install -r requirements.txt`, `.\venv\Scripts\python.exe seed_demo.py`, and `.\venv\Scripts\python.exe -m uvicorn main:app --reload`.)*

- Backend API URL: `http://127.0.0.1:8000`
- Swagger API Docs: `http://127.0.0.1:8000/docs`

### 3. Frontend Setup (Terminal 2)

```powershell
cd frontend
npm ci
npm run dev
```

*(If PowerShell blocks `npm.ps1`, use `npm.cmd ci` and `npm.cmd run dev`, or run from Command Prompt.)*

- Frontend URL: `http://localhost:5173`

---

## Demonstration Data

`backend/seed_demo.py` creates fictional symptom records if they do not already exist. It checks for existing records per patient before inserting, so running it repeatedly is safe and will not duplicate demo records or overwrite existing patient data.

- **`DEMO001`** — 5 fictional symptom records across 5 days (severities ranging from `7` down to `2`).
- **`DEMO002`** — 6 fictional symptom records across multiple days, including two records on the same day (`8` and `6`) to demonstrate daily average severity calculation and patient-specific filtering.

---

## How to Use HealthTrack

1. Open `http://localhost:5173` in your browser (loads `DEMO001` by default).
2. Select an existing patient from the **Existing patients** dropdown or type a new patient ID and click **Load patient**.
3. Enter a symptom description (up to 500 characters) in **Log a new symptom**.
4. Choose a severity from `1` to `10` using the slider.
5. Click **+ Save symptom**.
6. Review the updated **Symptom history** table (newest record at the bottom), **Summary cards** (all-time metrics), and **Severity trends** chart (last 30 UTC days).

---

## Database Design

Table: `symptom_logs` (stored in `backend/healthtrack.db`)

| Field | Data Type | Purpose | Validation / Constraints |
| --- | --- | --- | --- |
| `id` | `Integer` | Unique record identifier | Primary key, auto-increment |
| `patient_id` | `String(50)` | Identifies the patient | `NOT NULL`, 1–50 chars, `^[A-Za-z0-9_-]+$` |
| `description` | `String(500)` | Symptom text | `NOT NULL`, 1–500 non-whitespace chars |
| `severity` | `Integer` | Self-reported severity | `NOT NULL`, `CHECK (severity >= 1 AND severity <= 10)` |
| `timestamp` | `DateTime` | UTC creation timestamp | `NOT NULL`, defaults to current UTC time |

- **Index:** Composite index `ix_patient_timestamp` on `(patient_id, timestamp)` speeds up patient-specific history and 30-day trend queries.
- **Persistence:** `database.py` resolves `healthtrack.db` relative to `database.py` using `Path(__file__).resolve().parent`, so data persists across restarts regardless of working directory.
- **Why SQLite:** Zero-configuration, file-backed, persistent, and ideal for a single-user local prototype.

---

## API Documentation

| Method | Endpoint | Purpose | Expected Response |
| --- | --- | --- | --- |
| `GET` | `/` | Health check | `200 OK` with `{"message": "HealthTrack API is running"}` |
| `GET` | `/api/patients` | List distinct patient IDs | `200 OK` with sorted JSON array of strings |
| `POST` | `/api/symptoms` | Create a symptom record | `201 Created` with `{"message": ..., "log": {...}}` |
| `GET` | `/api/symptoms/{patient_id}` | Get patient history | `200 OK` with array sorted by `timestamp ASC, id ASC` |
| `GET` | `/api/trends/{patient_id}` | Get 30-day UTC daily averages | `200 OK` with array of `{date, average_severity, count}` |

### Example Valid Request (`POST /api/symptoms`)

```json
{
  "patient_id": "DEMO001",
  "description": "Headache",
  "severity": 6
}
```

**Response (`201 Created`):**

```json
{
  "message": "Symptom logged successfully",
  "log": {
    "patient_id": "DEMO001",
    "description": "Headache",
    "severity": 6,
    "id": 1,
    "timestamp": "2026-11-28T10:00:00+00:00"
  }
}
```

### Example Invalid Request (`POST /api/symptoms`)

```json
{
  "patient_id": "DEMO001",
  "description": "   ",
  "severity": 11
}
```

**Response (`422 Unprocessable Entity`):** FastAPI/Pydantic returns structured validation errors because `description` is empty after whitespace stripping and `severity` exceeds `10`.

- **Status Codes:** `200` (OK), `201` (Created), `422` (Validation Error), `500` (Safe database error message without stack traces).

---

## Severity Trend Calculation

`crud.get_severity_trends` calculates daily averages over the last **30 UTC calendar days**:

1. Computes `today` at `00:00:00` UTC, `start_date = today - 29 days`, and `end_date = today + 1 day`.
2. Filters `SymptomLog` rows for the requested `patient_id` within `[start_date, end_date)`.
3. Groups rows by UTC calendar date (`DATE(timestamp)`), averages `severity` (rounded to 2 decimal places), and counts entries per day.
4. Sorts results chronologically and omits days without records instead of plotting `0`.

**Example:** If a patient logs severities `3`, `6`, and `9` on the same UTC day, the daily average severity for that day is `(3 + 6 + 9) / 3 = 6.0`.

---

## Key Technical Decisions

- **React + Vite:** Component-based UI (`SymptomForm`, `SymptomTable`, `SeverityChart`, `SummaryCards`) keeps state predictable and code easy to maintain.
- **FastAPI:** Automatic OpenAPI/Swagger docs, fast development, and native Pydantic integration.
- **SQLite + SQLAlchemy:** Persistent local storage with parameterized ORM queries and database-level `CHECK` constraints.
- **Pydantic v2 Validation:** `ConfigDict(str_strip_whitespace=True)` and `strict=True` on `severity: int` reject whitespace-only text, floats, booleans, and numeric strings at the API boundary.
- **Separated Frontend & Backend:** Clear separation of concerns over REST JSON APIs.
- **Patient-Specific Filtering & Chronological Sorting:** Ensures patient records never mix and the newest entries appear at the bottom of the history table.
- **UTC Timestamps:** Prevents local timezone offsets from splitting or shifting daily trend buckets inconsistently.
- **Daily Average Severity:** Summarizes multiple same-day logs without distorting trends on days with no entries.
- **Isolated Test Databases:** Automated tests use in-memory and temporary SQLite databases so `healthtrack.db` is never modified.
- **Gitignore Exclusions:** Keeps `venv/`, `node_modules/`, `dist/`, and `*.db` out of version control.

---

## Validation and Error Handling

- **Empty / Whitespace / Long Inputs:** Rejected by both HTML form constraints (`maxLength=500`, disabled submit when blank) and Pydantic (`min_length=1`, `max_length=500`, `pattern=r"^[A-Za-z0-9_-]+$"`).
- **Invalid Severity Types & Bounds:** Rejects `< 1`, `> 10`, decimals (`5.5`), strings (`"5"`), booleans (`true`/`false`), and `null`.
- **Database Errors:** Failed writes roll back; all routes catch `SQLAlchemyError` and return safe HTTP `500` messages without internal stack traces.
- **Network & Refresh Errors:** `api.js` surfaces connection errors clearly; `SymptomForm` keeps user input if saving fails; `App.jsx` prevents stale patient responses via `requestSeqRef` + `loadedPatientId`; if saving succeeds but refreshing fails, existing data is preserved and a **Retry refresh** button is shown.

---

## Testing and Verification

### Run Backend Tests

```powershell
cd backend
.\venv\Scripts\python.exe -m pytest -v
```

- **Actual Result:** **29 passed, 0 failed** (1 Starlette `httpx` deprecation warning), covering health check, valid/boundary submissions, 17 invalid input cases, sorting & ID tie-breakers, patient isolation & listing, 30-day trend boundaries, `CHECK` constraints, `SQLAlchemyError` 500 handling, and file-backed DB persistence.

### Run Frontend Tests, Lint, and Build

```powershell
cd frontend
npm.cmd test
npm.cmd run lint
npm.cmd run build
```

- **Frontend Unit Tests (`node --test src/api.test.js`):** **5 passed, 0 failed** (verifies endpoint URLs, POST JSON payload, network error handling, and 422 validation error parsing).
- **ESLint (`eslint .`):** **Passed** (0 errors, 0 warnings).
- **Production Build (`vite build`):** **Passed** (built `dist/` in 10.18s).

---

## Security and Privacy Considerations

- Server-side Pydantic validation and SQLite `CHECK` constraints enforce data integrity.
- Parameterized SQLAlchemy ORM queries prevent SQL injection.
- CORS is restricted to `http://localhost:5173` and `http://127.0.0.1:5173`.
- Internal database exceptions are never exposed in API responses.
- `.gitignore` excludes local databases, `.env` files, and build/dependency artifacts.
- **Important:** Patient ID selection is for demonstration filtering only—it is **not** authentication or authorization. HealthTrack is a local prototype and must not be used to store real patient medical information.

---

## Current Limitations

- No user authentication or role-based access control.
- Single local SQLite database without cloud deployment or HTTPS.
- No edit/delete endpoints for existing symptom logs.
- No automated browser E2E suite (Playwright/Cypress); UI behavior was checked via unit tests, ESLint, Vite build, and source inspection.

---

## Future Improvements

- Add secure patient authentication and role-based access control for healthcare providers.
- Add symptom editing/deletion, symptom categories, and exportable PDF/CSV visit summaries.
- Deploy behind HTTPS with a managed production database and audit logging.
- Add browser-based E2E tests and accessibility audits.

---

## AI Usage

AI tools (**ChatGPT** and **Antigravity**) were used during the development of HealthTrack in accordance with the assignment's AI disclosure policy.

- **ChatGPT:** Assisted with understanding the assignment requirements, project planning, technology stack selection, initial backend and frontend implementation guidance, debugging, test planning, and documentation structure.
- **Antigravity:** Assisted with inspecting the existing VS Code project workspace, identifying and removing unused Vite/React scaffold files, updating `.gitignore` and the custom favicon, adding `GET /api/patients` and `SQLAlchemyError` handling on `GET` endpoints, improving frontend patient switching and save-then-refresh error handling, expanding `seed_demo.py` (`DEMO002`), expanding backend Pytest coverage and adding frontend API tests, running automated verification, drafting this `README.md`, and preparing Git commits.

### Verification and Changes After AI Assistance

- **Antigravity-executed verification:** Ran the 29 backend Pytest tests (29 passed), 5 frontend `node:test` API unit tests (5 passed), ESLint (`eslint .`, 0 errors), Vite production build (`vite build`), and `seed_demo.py` idempotency checks.
- **Static code inspection:** Reviewed all backend and frontend files for unused imports, missing error handling, stale-response bugs, and `.gitignore` exclusions.
- **Human verification:** Manual browser testing of the live UI and final submission packaging have not been claimed here and remain to be confirmed by the author before submission.
