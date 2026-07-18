# ClearBank Demo

A workshop banking application using HTML/Bootstrap, Flask, and SQLite. It is a demonstration only and must not be used for real banking.

## Run locally (PowerShell)

```powershell
cd BACKEND
python3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:BANKING_SECRET_KEY = "replace-this-with-a-long-random-local-secret"
python run.py
```

Open `http://127.0.0.1:5000`. Use `demo` / `DemoPass123!` for the seeded demo account. The database is created automatically at `BACKEND/data/banking.db`.

## Test

```powershell
cd BACKEND
.\.venv\Scripts\Activate.ps1
pytest
```

For production, use HTTPS, environment-managed secrets, a production WSGI server, structured logging, backups, and an appropriate production database.
