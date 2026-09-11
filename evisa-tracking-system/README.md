# EES-Inspired Digital Visa Tracking and Airport Verification System

A full-stack learning and portfolio project that simulates a digital visa platform inspired by the EU Entry/Exit System (EES) and e-visa workflows.

**This is not a real government system.** It demonstrates end-to-end software design: authentication, role-based access, document handling, admin approval, QR-based verification, and border entry/exit tracking.

---

## Table of contents

- [Features](#features)
- [Tech stack](#tech-stack)
- [Architecture](#architecture)
- [Project structure](#project-structure)
- [Database tables](#database-tables)
- [API endpoints](#api-endpoints)
- [Frontend pages](#frontend-pages)
- [Getting started](#getting-started)
- [Demo walkthrough](#demo-walkthrough)
- [Screenshots](#screenshots)
- [Environment variables](#environment-variables)
- [Deployment Guide](#deployment-guide)
- [Future improvements](#future-improvements)

---

## Features

### Traveller
- Register and login with JWT authentication
- Submit a visa application (one per traveller)
- Upload documents (passport, photo, insurance, ticket, hotel, bank statement)
- View visa dashboard: status, days left, QR code, documents
- 90/180 day Schengen-style stay calculator
- Entry/exit travel history
- In-app notifications with mark-as-read

### Admin
- List all visa applications
- Review application details and traveller info
- Verify or reject documents with reasons
- Approve or reject applications
- Generate unique 6-digit visa code + QR image

### Airport officer
- Verify 6-digit visa code at checkpoint
- See Entry Allowed: Yes/No with traveller details
- Record airport ENTRY and EXIT events

### System
- Role-based access control (traveller, admin, officer)
- Local file storage for uploads and QR images
- PostgreSQL persistence with Alembic migrations
- Auto notifications on key events (apply, upload, approve, code generated, etc.)

---

## Tech stack

| Layer | Technologies |
|-------|----------------|
| **Frontend** | React 19, Vite 6, Tailwind CSS 4, React Router 7, Axios |
| **Backend** | FastAPI, Python, Pydantic, SQLAlchemy, Alembic |
| **Database** | PostgreSQL |
| **Auth** | JWT (python-jose), bcrypt password hashing |
| **Files** | Local `uploads/` storage, qrcode + Pillow for QR PNG |

---

## Architecture

```
┌─────────────┐     HTTP/JSON      ┌─────────────┐     SQL      ┌────────────┐
│   React     │ ◄──────────────► │   FastAPI   │ ◄──────────► │ PostgreSQL │
│  (Vite)     │   JWT in header  │   Backend   │              │  evisa_db  │
└─────────────┘                  └──────┬──────┘              └────────────┘
                                        │
                                        ▼
                                 ┌─────────────┐
                                 │  uploads/   │
                                 │  documents  │
                                 │  qr_codes   │
                                 └─────────────┘
```

### Request flow (simplified)

1. **Traveller** applies and uploads documents → stored in DB + `uploads/`
2. **Admin** verifies documents → approves application → generates code + QR
3. **Traveller** sees active visa with code on dashboard
4. **Officer** verifies code at airport → records entry/exit
5. **Traveller** sees history, stay calculator, and notifications update

### Backend layers

```
app/
├── api/v1/routes/    ← HTTP endpoints (thin)
├── services/         ← Business logic
├── models/           ← SQLAlchemy tables
├── schemas/          ← Pydantic request/response
├── core/             ← Config, DB, security
└── utils/            ← Helpers (e.g. code generator)
```

---

## Project structure

```
evisa-tracking-system/
├── backend/                 # FastAPI API server
│   ├── app/
│   ├── alembic/
│   ├── uploads/
│   ├── requirements.txt
│   └── .env
├── frontend/                # React SPA
│   ├── src/
│   ├── package.json
│   └── .env
├── docs/
│   └── screenshots/         # Add demo screenshots here
└── README.md                # This file
```

---

## Database tables

| Table | Key fields | Purpose |
|-------|------------|---------|
| `users` | id, name, email, password_hash, role, passport_number, nationality | Authentication and roles |
| `visa_applications` | user_id, country, visa_type, travel dates, application_status, issue_date, expiry_date | Visa application lifecycle |
| `documents` | application_id, document_type, file_url, status, rejection_reason | Uploaded files metadata |
| `visa_codes` | application_id, code (6-digit), qr_code_url, status, expires_at | Airport verification codes |
| `entry_exit_records` | user_id, visa_code_id, type (ENTRY/EXIT), country, airport, recorded_by_officer_id | Border crossing log |
| `notifications` | user_id, message, is_read | Dashboard messages |

### Application statuses

`SUBMITTED` → `DOCUMENTS_PENDING` → `UNDER_REVIEW` → `APPROVED` → `ACTIVE`  
Also: `REJECTED`, `EXPIRED`, `BLOCKED`

---

## API endpoints

Base URL: `http://127.0.0.1:8000/api/v1`  
Interactive docs: `http://127.0.0.1:8000/docs`

### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Server + database status |

### Auth

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/register` | No | Register user |
| POST | `/auth/login` | No | Login, returns JWT |
| GET | `/auth/me` | Yes | Current user profile |

### Visa (traveller)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/visa/apply` | Submit application |
| GET | `/visa/my-application` | Get own application |
| GET | `/visa/dashboard` | Full traveller dashboard |
| GET | `/visa/status` | Status summary |
| GET | `/visa/days-left` | Days remaining |
| GET | `/visa/stay-calculator` | 90/180 day calculation |

### Documents (traveller)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/documents/upload` | Multipart file upload |
| GET | `/documents/my-documents` | List uploaded documents |

### Admin

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/admin/applications` | List all applications |
| GET | `/admin/applications/{id}` | Application detail |
| POST | `/admin/documents/{id}/verify` | Verify document |
| POST | `/admin/documents/{id}/reject` | Reject document |
| POST | `/admin/applications/{id}/approve` | Approve application |
| POST | `/admin/applications/{id}/reject` | Reject application |
| POST | `/admin/applications/{id}/generate-code` | Generate code + QR |

### Officer

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/officer/verify/{code}` | Verify 6-digit code |
| POST | `/officer/record-entry` | Record ENTRY |
| POST | `/officer/record-exit` | Record EXIT |

### Entry/exit & notifications

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/entry-exit/history` | Travel history (role-based) |
| GET | `/notifications` | List notifications |
| PATCH | `/notifications/{id}/read` | Mark notification read |

---

## Frontend pages

| Route | Role | Page |
|-------|------|------|
| `/` | Public | Home + demo guide |
| `/login` | Public | Sign in |
| `/register` | Public | Create account |
| `/traveller/dashboard` | Traveller | Visa dashboard |
| `/traveller/apply` | Traveller | Visa application form |
| `/traveller/documents` | Traveller | Document upload |
| `/traveller/history` | Traveller | Entry/exit history |
| `/traveller/notifications` | Traveller | Notifications inbox |
| `/admin/dashboard` | Admin | Applications list |
| `/admin/applications/:id` | Admin | Review & actions |
| `/officer/dashboard` | Officer | Verify + record entry/exit |

---

## Getting started

### Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **PostgreSQL 14+** (local or Docker)

### 1. Clone and enter project

```powershell
cd evisa-tracking-system
```

### 2. Backend setup

```powershell
cd backend

# Create database in PostgreSQL first:
# CREATE DATABASE evisa_db;

copy .env.example .env
# Edit DATABASE_URL with your PostgreSQL password

python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

alembic upgrade head

uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Verify: `http://127.0.0.1:8000/health` → `{"status":"ok","database":"connected"}`

### 3. Frontend setup

Open a **second terminal**:

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```

Open: **http://127.0.0.1:5173**

### 4. Production build (optional)

```powershell
cd frontend
npm run build
npm run preview
```

---

## Demo walkthrough

Use this flow for interviews or placement demos:

| Step | Role | Action |
|------|------|--------|
| 1 | Traveller | Register → Apply for visa → Upload passport |
| 2 | Admin | Login with private credentials → Review → Verify → Approve → Generate code |
| 3 | Officer | Login with private credentials → Verify code → Record entry |
| 4 | Traveller | Dashboard shows QR + code → Check travel history |
| 5 | Officer | Record exit |
| 6 | Traveller | View stay calculator + notifications |

**Public access notes:**

- Public users can register **only as travellers**.
- Admin and Border Officer accounts are **private/internal**.
- Admin/officer credentials are **never shown** in the frontend UI.
- Admin/officer accounts are created only via the seed script (or direct database), not public registration.

---

## Screenshots

Add your demo screenshots to `docs/screenshots/` and embed them here:

| Screenshot | Path |
|------------|------|
| Home page | `docs/screenshots/home.png` |
| Traveller dashboard | `docs/screenshots/traveller-dashboard.png` |
| Admin review | `docs/screenshots/admin-review.png` |
| Officer verification | `docs/screenshots/officer-verify.png` |
| QR code + visa code | `docs/screenshots/visa-qr.png` |

Example markdown after adding images:

```markdown
![Traveller Dashboard](docs/screenshots/traveller-dashboard.png)
```

---

## Environment variables

### Backend (`backend/.env`)

| Variable | Example | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql://postgres:pass@localhost:5432/evisa_db` | PostgreSQL connection |
| `SECRET_KEY` | long random string | JWT signing key |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Token lifetime |
| `BACKEND_CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Allowed frontend origins (comma-separated) |
| `UPLOAD_DIR` | `uploads` | Local upload folder |

### Frontend (`frontend/.env`)

| Variable | Example | Description |
|----------|---------|-------------|
| `VITE_API_BASE_URL` | `http://localhost:8000/api/v1` | Backend API base URL |

---

## Deployment Guide

Deploy this project as:

1. **PostgreSQL** → Render  
2. **FastAPI backend** → Render Web Service  
3. **React frontend** → Vercel  

**Important about uploads:**  
Uploaded documents and generated QR codes are stored locally for demo purposes. On cloud platforms with ephemeral storage (like Render free disk), files may be reset after redeploy/restart. For production, use Cloudinary, Supabase Storage, AWS S3, or persistent storage. Local upload code is unchanged for this demo.

### 1. Render PostgreSQL

Create a PostgreSQL database on Render:

| Setting | Value |
|---------|--------|
| Name | `digital-visa-db` |
| Database Name | `evisa_db` |
| User | `evisa_user` |

After creation, copy the **Internal Database URL** (use this for the backend on Render).

> Tip: If the URL starts with `postgres://`, the app auto-converts it to `postgresql://` for SQLAlchemy.

### 2. Render FastAPI backend

Create a **Web Service** from your GitHub repo:

| Setting | Value |
|---------|--------|
| Runtime | Python |
| Root Directory | `evisa-tracking-system/backend` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `sh -c "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT"` |

**Environment variables (Render):**

| Key | Value |
|-----|--------|
| `DATABASE_URL` | Render **Internal** Database URL |
| `SECRET_KEY` | Strong random secret (do not use the example) |
| `ALGORITHM` | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` |
| `BACKEND_CORS_ORIGINS` | `https://YOUR-VERCEL-APP.vercel.app,http://localhost:5173,http://127.0.0.1:5173` |

After deploy, test:

- `https://YOUR-RENDER-BACKEND.onrender.com/health`
- `https://YOUR-RENDER-BACKEND.onrender.com/docs`

**Seed users (Render Shell):**

```bash
python -m scripts.seed_test_users
```

This seeds:

- Optional traveller demo account (for internal testing)
- Private admin and officer accounts (not shown in the UI)

Public registration always creates **travellers only**.  
Do **not** publish admin/officer credentials in the frontend or public docs.

### 3. Vercel React frontend

Create a Vercel project from the same GitHub repo:

| Setting | Value |
|---------|--------|
| Framework Preset | Vite |
| Root Directory | `evisa-tracking-system/frontend` |
| Install Command | `npm install` |
| Build Command | `npm run build` |
| Output Directory | `dist` |

**Environment variable (Vercel):**

| Key | Value |
|-----|--------|
| `VITE_API_BASE_URL` | `https://YOUR-RENDER-BACKEND.onrender.com/api/v1` |

### 4. Final CORS sync

1. Copy your Vercel URL (e.g. `https://digital-visa-xyz.vercel.app`)
2. Update Render `BACKEND_CORS_ORIGINS` to include that URL
3. Redeploy the Render backend

### 5. Final testing flow

1. Open the Vercel frontend  
2. Login as traveller → apply → upload documents  
3. Login as admin → verify docs → approve → generate code  
4. Login as officer → verify code → record entry/exit  

---

## Future improvements

- [ ] Email notifications (SMTP) instead of in-app only
- [ ] Cloud file storage (S3/Azure Blob) instead of local uploads
- [ ] Refresh tokens and secure httpOnly cookies
- [ ] Admin user management (no public admin registration)
- [ ] Real QR scanner via device camera
- [ ] Docker Compose for one-command setup
- [ ] Unit and integration tests (pytest + Vitest)
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] Multi-language UI (i18n)
- [ ] Audit log table for admin/officer actions

---

## Build phases completed

All 23 learning phases are complete:

| Phases | Scope |
|--------|--------|
| 0–16 | Backend (FastAPI, DB, auth, visa flow, officer, notifications) |
| 17–22 | Frontend (React app, all role UIs, polish) |
| 23 | Final documentation (this README) |

---

## License & disclaimer

Built for **education and portfolio demonstration only**.  
Not affiliated with any government or immigration authority.

For backend-specific setup details, see [backend/README.md](backend/README.md).  
For frontend dev notes, see [frontend/README.md](frontend/README.md).
