# Backend — E-Visa Tracking System

FastAPI + PostgreSQL backend. For the full project overview, architecture, and demo guide, see the [root README](../README.md).

## Quick start

```powershell
cd backend
copy .env.example .env
# Edit DATABASE_URL in .env

python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

alembic upgrade head
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- Health: http://127.0.0.1:8000/health
- Swagger: http://127.0.0.1:8000/docs
- Uploads served at: http://127.0.0.1:8000/uploads/

## Database setup

Create PostgreSQL database:

```sql
CREATE DATABASE evisa_db;
```

Connection string format in `.env`:

```
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/evisa_db
```

## Migrations

```powershell
alembic upgrade head    # apply migrations
alembic current         # show current version
```

Current head: `001_create_all_tables`

## Project layout

```
backend/
├── app/
│   ├── api/v1/routes/     # Endpoints
│   ├── services/          # Business logic
│   ├── models/            # SQLAlchemy models
│   ├── schemas/           # Pydantic schemas
│   ├── core/              # config, database, security
│   └── main.py
├── alembic/
├── uploads/               # documents + qr_codes
├── requirements.txt
└── .env
```

## Tables

`users`, `visa_applications`, `documents`, `visa_codes`, `entry_exit_records`, `notifications`

See [root README](../README.md#database-tables) for full schema documentation.
