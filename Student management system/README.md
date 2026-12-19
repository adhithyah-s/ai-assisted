# Student Management System

A local college office application for maintaining student records, courses, enrollments, attendance and marks. Admins manage records; students can see only their own profile and academic information. The frontend uses React 18, React Router 6 and Vite; the API uses Flask, SQLAlchemy and SQLite.

## Set up

Prerequisites: Python 3.11 or newer and Node.js 20 or newer. Run commands from this project directory. On Windows PowerShell:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend/.env` and replace both placeholder secret values with different random values. For each value, run `.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"`. Keep `.env` private. The database defaults to `backend/instance/sms.db`.

**The seed command deletes and recreates every table in the database selected by `DATABASE_URL`.** Run it only against a disposable local database:

```powershell
.\.venv\Scripts\python.exe seed.py
.\.venv\Scripts\python.exe run.py
```

In another terminal:

```powershell
cd frontend
npm.cmd install
Copy-Item .env.example .env
npm.cmd run dev
```

Open `http://localhost:5173`. The API runs at `http://localhost:5000`. On macOS or Linux, use `.venv/bin/python` and `npm` instead. The API only allows the configured `CORS_ORIGIN`, which defaults to `http://localhost:5173`.

## Demo accounts

These credentials are created by the seed script for local demonstrations only. Never use them for real data.

| Role | Email | Password |
|---|---|---|
| Admin | `admin@sms.test` | `Admin@123` |
| Student | `asha.rao@sms.test` | `Student@123` |

The seed provides five departments, 30 students (two inactive), ten courses, enrollments, attendance and sample assessment marks. Creating a student in the app generates a temporary password shown once on the success screen.

## Verify

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -q
cd ../frontend
npm.cmd run lint
npm.cmd run build
```

The tests use in-memory databases. The manual demo and acceptance checklist are in [testing-and-acceptance.md](testing-and-acceptance.md); implementation status and outstanding checks are in [plan.md](plan.md).

## Known limitations

- The browser-based acceptance checklist, responsive and accessibility review, screenshots and demo rehearsal remain to be completed.
- `npm audit` reports advisories against React Router 6. The available patched release is React Router 7, which conflicts with this project's specified version constraint. Review the dependency and approve a version change before deployment; this is a local-development demo.
- Concurrent roster edits use the last saved values. CSV export uses paginated requests and is not a point-in-time snapshot.
- Database migrations and deployment are outside the plan. `create_all()` does not upgrade an existing schema; back up data and plan a migration before changing an existing database.
- Automated coverage does not yet cover every acceptance scenario. The code still needs the plan's maintainability review, including moving route logic into services and completing client-side field validation.

The guides alongside this file describe the [API](api-spec.md), [database](database-schema.md), [requirements](requirements.md) and [project plan](plan.md).
