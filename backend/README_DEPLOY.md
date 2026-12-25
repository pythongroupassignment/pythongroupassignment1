# Student Registration System — Flask API backend

This folder is a Flask backend intended to be used with the React frontend.

## Files
- `app.py`: Flask application factory and Gunicorn entry point.
- `api.py`: API Blueprint and role-protected routes.
- `service.py`: registration, authentication, editing, grading and deletion logic.
- `database.py`: SQLite schema and automatic addition of `password_hash` and `cgpa`.
- `models.py`: Student data model.
- `validation.py`: input and CGPA validation.
- `exceptions.py`: application exceptions.
- `file_handler.py`: exports all students to a text file.

## Local run (PowerShell)
From this backend directory:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.text
$env:STUDENT_REGISTRATION_KEY="your-student-registration-key"
$env:REGISTRAR_KEY="your-registrar-key"
$env:TEACHER_KEY="your-teacher-key"
python app.py
```

API health check: `http://127.0.0.1:5000/health`

## Render
Set the Render service root directory to `backend` if this folder is inside the repository at `backend/`.

Build command:
```bash
pip install -r requirements.text
```

Start command:
```bash
gunicorn app:app
```

Add environment variables in Render:
- `STUDENT_REGISTRATION_KEY`
- `REGISTRAR_KEY`
- `TEACHER_KEY`
- `FRONTEND_ORIGIN` (your deployed React site origin, e.g. `https://your-frontend.example`)
- `SQLITE_PATH` (e.g. `/var/data/students.db` when a persistent disk is mounted at `/var/data`)

Attach a Render persistent disk mounted at `/var/data` if you use SQLite in production. Set `SQLITE_PATH=/var/data/students.db`.

## Important notes
1. This is a backend integration package. It does not contain or replace your React `App.jsx`.
2. The API routes use `/api` as their prefix.
3. Student registration uses `POST /api/students/register` and requires `registration_key`.
4. Student login uses `POST /api/auth/login` with `{ "role":"student", "student_id":"...", "password":"..." }`.
5. Registrar/teacher login uses `{ "role":"registrar", "key":"..." }` or `{ "role":"teacher", "key":"..." }`.
6. The token is sent as `Authorization: Bearer <token>`.
7. In-memory login sessions are lost on server restart; users must log in again.
8. The legacy four-column students table is upgraded in place by adding `password_hash` and `cgpa`. Existing records remain, but existing students need a password set/reset before they can log in.
9. Confirm the React frontend's field names and URL paths match these endpoints before production use.
