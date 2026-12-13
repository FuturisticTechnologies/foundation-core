# PayrollFuturistic

A UK-compliant, API-first Payroll SaaS platform by **Snovasys Software Solutions Ltd**.

Aligned with HMRC regulations (PAYE, NI, RTI, statutory payments), pension
auto-enrolment, and UK GDPR.

---

## Status

**Milestone 1 — Project Initiation, Requirement Finalisation, Architecture Design**
(10 Apr 2026 – 30 Apr 2026)

This repository contains the foundational scaffold: runnable backend, runnable
frontend, reference database, architecture and requirement documentation, and
CI/CD pipelines. Every subsequent milestone builds on this base.

See [`docs/`](./docs) for requirements, architecture, data model, HMRC compliance
notes, security/GDPR posture, API design and deployment guides.

---

## Tech stack

| Layer        | Choice                              | Why                                                      |
|--------------|-------------------------------------|----------------------------------------------------------|
| Backend API  | **Python 3.12 + FastAPI**           | Async, typed, API-first, excellent HMRC/integration DX   |
| ORM          | **SQLAlchemy 2.x (async) + Alembic**| Mature, type-safe, migration-driven schema               |
| Frontend     | **Angular 18 (standalone)**         | Enterprise-grade, opinionated, strong typing             |
| Database     | **PostgreSQL 16**                   | Strict types, numeric precision, RLS, JSONB for audit    |
| Cache / Jobs | **Redis 7**                         | Session store, rate limit, background task broker        |
| Auth         | **OAuth2 + JWT (PyJWT)**            | Standard, stateless, SSO-ready                           |
| Runtime      | **Docker Compose**                  | One command brings the whole stack up                    |
| CI           | **GitHub Actions**                  | Lint, test, type-check, SCA, container build             |

See [`docs/02-architecture.md`](./docs/02-architecture.md) for the full picture.

---

## Local setup

Everything a new developer needs to install and run the project on their own
machine. There are two ways to run it:

- **Docker Compose (recommended)** — one command brings up Postgres, Redis, the
  backend and the frontend.
- **Native** — a Python virtual environment and the Angular dev server on your
  machine, against the Compose Postgres, a native Postgres, or SQLite.

Commands are for **Windows PowerShell**. Where macOS, Linux or Git Bash differ,
the difference is noted next to the command.

### 1. Prerequisites

| Tool | Version | What it is for |
|------|---------|----------------|
| Git | Any recent 2.x (not pinned) | Cloning the repository; runs the pre-commit hook |
| Docker Desktop (or Docker Engine + Compose v2) | Compose v2 (`docker compose`, not `docker-compose`). Pulls `postgres:16-alpine`, `redis:7-alpine`, `python:3.12-slim` and `node:24-alpine` | Running the whole stack (recommended) |
| Python | **3.12** — `backend/Dockerfile`, CI and `pyproject.toml` | Native backend, Alembic, tests, ruff, mypy. 3.13+ does not install on Windows (see [Troubleshooting](#9-troubleshooting)) |
| Node.js + npm | **Node 20** LTS as in CI (Angular 18.2 accepts `^18.19.1`, `^20.11.1` or `>=22`; the Docker image uses Node 24). npm ships with Node | Native frontend: dev server, unit tests, production build |
| PostgreSQL | 16 — *optional* | Only for a native backend against a native Postgres instead of the `postgres` container |
| Google Chrome | *optional* | Frontend unit tests (Karma `ChromeHeadless`) |
| GNU Make | *optional* | The `Makefile` shortcuts. Not bundled with Git for Windows; every target is a single command you can run directly |
| pre-commit | *optional* (`pip install pre-commit`) | Local hooks from `.pre-commit-config.yaml` (ruff, append-only migrations) |

Compose also starts Redis 7, but no Milestone 1 code uses it yet, so a native
run does not need it.

### 2. Get the code

```powershell
git clone https://github.com/FuturisticTechnologies/foundation-core.git
cd foundation-core
git checkout development
```

`development` is the integration branch — branch from it for day-to-day work.
`main` holds the released Milestone 1.

### 3. Configure

There are two env files, one for each way of running:

| Copy | To | Read by |
|------|----|---------|
| `.env.example` | `.env` | Docker Compose (variable substitution in `docker-compose.yml`) |
| `backend/.env.example` | `backend/.env` | The backend when run natively. It is read from the current directory, so start the backend from `backend/` |

```powershell
Copy-Item .env.example .env
Copy-Item backend\.env.example backend\.env
```

On macOS, Linux or Git Bash use `cp .env.example .env` and
`cp backend/.env.example backend/.env`. Both files are git-ignored.

The defaults are safe development values and work unchanged. The ones that
matter:

| Variable | Default | Notes |
|----------|---------|-------|
| `DATABASE_URL` / `DATABASE_URL_SYNC` | user `payroll`, password `payroll_dev_pwd`, database `payroll` on `postgres:5432` (root `.env`) or `localhost:5432` (`backend/.env`) | Async URL for the app, sync URL for Alembic — keep both on the same database. See [Database](#5-database) for SQLite |
| `APP_SECRET_KEY` | `change-me-in-production-…` | JWT signing key, at least 32 characters. The placeholder is rejected only when `APP_ENV=production` |
| `LOCAL_ADMIN_EMAIL` / `LOCAL_ADMIN_PASSWORD` | `admin@payrollfuturistic.co.uk` / `Admin12345!` | Development admin created on startup (password at least 8 characters) |
| `APP_CORS_ORIGINS` | `http://localhost:4200,http://127.0.0.1:4200` | Must include the origin the frontend is served from |
| `POSTGRES_PORT`, `REDIS_PORT`, `BACKEND_PORT`, `FRONTEND_PORT` | `5432`, `6379`, `8000`, `4200` | Host ports Compose publishes (root `.env` only) |
| `HMRC_CLIENT_ID` / `HMRC_CLIENT_SECRET` | empty | Not needed locally. Real credentials come from the vault — never put them in `.env` |

The frontend has no env file and reads no environment variables. The API URL
used by `npm start` is set in
`frontend/src/environments/environment.development.ts`
(`http://127.0.0.1:8000/api/v1`).

### 4. Run locally

#### Option A — Docker Compose (recommended)

With Docker Desktop running, from the repository root:

```powershell
docker compose up --build
```

This starts `postgres` and `redis`, then `backend` (runs `alembic upgrade head`,
then uvicorn with `--reload`) and `frontend` (the Angular dev server).
`backend/` and `frontend/` are mounted into the containers, so code edits reload
without a rebuild. Add `-d` to run in the background, then follow a service with
`docker compose logs -f backend`.

#### Option B — Native

1. **Start a database.** The quickest is the Compose Postgres on its own —
   `backend/.env` already points at it:

   ```powershell
   docker compose up -d postgres
   ```

   Or use a native PostgreSQL 16, or SQLite with no server at all — see
   [Database](#5-database).

2. **Backend**, from `backend/`:

   ```powershell
   cd backend
   py -3.12 -m venv .venv
   .venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   alembic upgrade head            # Postgres only - skip for SQLite
   uvicorn app.main:app --reload
   ```

   On macOS/Linux create the venv with `python3.12 -m venv .venv` and activate
   it with `source .venv/bin/activate`; in Git Bash use
   `source .venv/Scripts/activate`. `requirements.txt` also installs the test
   and lint tools.

3. **Frontend**, in a second terminal, from `frontend/`:

   ```powershell
   cd frontend
   npm ci
   npm start
   ```

   `npm start` runs `ng serve` on http://localhost:4200 and calls the backend at
   `http://127.0.0.1:8000/api/v1`, so keep the backend on port 8000.

### 5. Database

**Postgres (Compose and CI).** The first time the `postgres` container starts
with an empty volume it runs `infra/postgres/init.sql`, which creates the
`pgcrypto` and `citext` extensions and the `payroll`, `audit` and `reference`
schemas. Tables are managed by Alembic: the backend container applies
migrations every time it starts; natively you run `alembic upgrade head` from
`backend/`. Milestone 1 has one revision, `20260410_0001` (`users`,
`employees`, `audit_logs`), in `backend/app/db/migrations/versions/`.

To add a migration, run `alembic revision --autogenerate -m "describe the change"`
from `backend/` (or `make revision msg="..."` against Compose). Revisions already
on `main` are append-only — never edit one; the `no-edited-migrations`
pre-commit hook enforces this.

**Native PostgreSQL 16.** Create a role and database that match `backend/.env`,
then migrate from `backend/`:

```sql
CREATE ROLE payroll LOGIN PASSWORD 'payroll_dev_pwd';
CREATE DATABASE payroll OWNER payroll;
```

```powershell
alembic upgrade head
```

The migration creates the extensions it needs itself.

**SQLite (no database server).** For a quick backend-only run, set these in
`backend/.env`:

```env
DATABASE_URL=sqlite+aiosqlite:///./payrollfuturistic-dev.db
DATABASE_URL_SYNC=sqlite:///./payrollfuturistic-dev.db
```

With SQLite the backend creates its tables on startup. Do **not** run
`alembic upgrade head` — the migration is Postgres-only. The database file,
`backend/payrollfuturistic-dev.db`, is git-ignored.

**Seed data.** There are no seed scripts. On startup, in any `APP_ENV` other
than `production`, the backend creates the development admin from
`LOCAL_ADMIN_EMAIL` / `LOCAL_ADMIN_PASSWORD` if it does not exist. On Postgres
the tables must exist first, so migrate before starting the backend (Compose
does this for you).

### 6. Verify

| What | URL | Expect |
|------|-----|--------|
| Frontend | http://localhost:4200 | Dashboard, Employees and Health pages |
| Liveness | http://localhost:8000/api/v1/health | `{"status":"ok",...}` |
| Readiness (checks the database) | http://localhost:8000/api/v1/health/ready | `{"status":"ready","database":"ok"}`; HTTP 503 if the database is unreachable |
| Milestone | http://localhost:8000/api/v1/meta/milestone | `"milestone":"1"` |
| OpenAPI docs | http://localhost:8000/docs (ReDoc at `/redoc`) | Swagger UI |
| Postgres | `localhost:5432`, database `payroll` | User `payroll`, password `payroll_dev_pwd` |

The development admin is seeded automatically in non-production environments:

| Email | Password |
|-------|----------|
| `admin@payrollfuturistic.co.uk` | `Admin12345!` |

To check the login from PowerShell (`curl` there is an alias for
`Invoke-WebRequest`; use `curl.exe` if you prefer curl):

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/auth/login `
  -ContentType 'application/json' `
  -Body '{"email":"admin@payrollfuturistic.co.uk","password":"Admin12345!"}'
```

It returns an `access_token` (a bearer JWT). The snippet uses `127.0.0.1`
because a native uvicorn listens on IPv4 only, and Windows PowerShell tries
`localhost` over IPv6 first, which adds about two seconds to every request.

### 7. Tests and linters

CI runs these on every pull request (`.github/workflows/`). Run them the same
way before you push.

**Backend** — `ci-backend.yml`, Python 3.12, from `backend/` with the venv
active:

```powershell
ruff check app tests     # blocking
mypy app                 # non-blocking in M1 (CI runs `mypy app || true`); currently reports errors
alembic upgrade head     # blocking; needs Postgres
pytest                   # blocking
```

`tests/conftest.py` points the tests at a throwaway SQLite file in your temp
directory unless `DATABASE_URL` and `DATABASE_URL_SYNC` are already set in the
environment, so `pytest` needs no database whatever `backend/.env` says. CI sets
both to its Postgres 16 service. To do the same, point them at a freshly
migrated Postgres (for example, the Compose one after `docker compose down -v`):

```powershell
$env:DATABASE_URL = 'postgresql+asyncpg://payroll:payroll_dev_pwd@localhost:5432/payroll'
$env:DATABASE_URL_SYNC = 'postgresql+psycopg2://payroll:payroll_dev_pwd@localhost:5432/payroll'
pytest
```

In Git Bash, macOS or Linux use `export DATABASE_URL=...` instead. Inside
Compose, run `docker compose exec backend pytest -q`.

**Frontend** — `ci-frontend.yml`, Node 20, from `frontend/`:

```powershell
npm ci
npm test -- --watch=false --browsers=ChromeHeadless    # non-blocking in CI; needs Chrome
npm run build -- --configuration production           # blocking
```

No frontend linter is configured (there is no ESLint), so there is no
`npm run lint`. `make frontend-lint` only says so.

**Security scans** — `ci-security.yml`, report-only in M1:

```powershell
pip install pip-audit
pip-audit -r requirements.txt          # from backend/
npm audit --audit-level=high           # from frontend/
```

**Pre-commit hooks** (optional, they mirror CI): from the repository root run
`pip install pre-commit`, then `pre-commit install`.

### 8. Stop and reset

| Goal | Command |
|------|---------|
| Stop Compose, keep data | `Ctrl+C`, or `docker compose down` if you started it with `-d` |
| Wipe Postgres and Redis (deletes all local data) | `docker compose down -v` — the next `up` re-runs `init.sql`, the migrations and the admin seed |
| Stop the native backend or frontend | `Ctrl+C` in its terminal; `deactivate` leaves the venv |
| Rebuild a native Postgres schema | `alembic downgrade base`, then `alembic upgrade head` (from `backend/`) |
| Reset SQLite | Stop the backend and delete `backend\payrollfuturistic-dev.db` |

### 9. Troubleshooting

- **`pip install` tries to compile `asyncpg` or `psycopg2-binary` and fails.**
  The venv uses Python 3.13 or newer. The pinned `asyncpg==0.29.0` and
  `psycopg2-binary==2.9.9` publish Windows wheels only up to 3.12. Delete
  `.venv` and recreate it with `py -3.12 -m venv .venv`. If `python` opens the
  Microsoft Store, use the `py` launcher instead.
- **`Activate.ps1 cannot be loaded because running scripts is disabled`.**
  Allow local scripts once with
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or skip activation and
  run `.venv\Scripts\python.exe -m uvicorn app.main:app --reload`.
- **`/api/v1/health/ready` returns 503 and the backend logs
  `database.init_skipped`.** It cannot reach the Postgres in `backend/.env`. It
  still starts and `/api/v1/health` answers, but it does not fall back to
  anything and skips the admin seed. Start `docker compose up -d postgres`, or
  switch to the SQLite URLs, then restart the backend.
- **The admin login returns 401 on Postgres.** The backend started before the
  tables existed, so the admin seed was skipped. Run `alembic upgrade head`
  and restart the backend.
- **`alembic upgrade head` fails with `near "EXTENSION": syntax error`.**
  `backend/.env` points at SQLite and the migration is Postgres-only. With
  SQLite, just start the backend.
- **Compose reports `port is already allocated`.** Something on your machine
  already uses 5432, 6379, 8000 or 4200 — often a native Postgres. Change
  `POSTGRES_PORT`, `REDIS_PORT`, `BACKEND_PORT` or `FRONTEND_PORT` in `.env`. If
  you move the backend off 8000, also change `apiBaseUrl` in
  `frontend/src/environments/environment.development.ts`.

---

## Repository layout

```
foundation-core/
├── backend/              FastAPI application, models, migrations, tests
├── frontend/             Angular 18 standalone application
├── docs/                 Architecture, requirements, compliance, API
├── infra/                Database init scripts, local dev infra
├── .github/workflows/    CI pipelines
├── docker-compose.yml    Local orchestration
├── Makefile              Developer shortcuts
└── .env.example          Template environment variables
```

---

## Developer shortcuts

```bash
make up            # docker compose up --build
make down          # docker compose down
make logs          # tail all service logs
make backend-sh    # shell into the backend container
make backend-test  # run backend tests
make frontend-sh   # shell into the frontend container
make migrate       # alembic upgrade head
make lint          # ruff + mypy (non-blocking); no frontend linter yet
```

`make` is not bundled with Git for Windows; each target is one `docker compose`
command you can run directly (see the `Makefile`). `make backend-lint` runs
ruff, then mypy without failing on its errors, as CI does. `make frontend-lint`
only reports that no frontend linter is configured. `make frontend-test` needs
Chrome, which the `node:24-alpine` frontend image does not include.

---

###  Core payroll capabilities

| Capability | Description |
|---|---|
| Employee payroll processing | Monthly and weekly pay cycles |
| PAYE calculations | Income tax per HMRC tax tables and tax codes |
| National Insurance | NI categories A–X, Class 1 primary/secondary |
| Pension auto-enrolment | UK-compliant schemes (NEST, People's Pension, etc.) |
| Statutory payments | SSP (Sick), SMP (Maternity), SPP (Paternity) |
| Tax codes & allowances | 1257L, BR, D0, D1, NT, K-codes, emergency codes |
| Payslip generation | Digital payslips, downloadable PDF |
| Deductions & adjustments | Pre-tax and post-tax, loans, advances, court orders |
## Compliance & security

- **HMRC**: PAYE, NI, RTI (FPS/EPS), P60, P45, tax code handling — see
  [`docs/05-hmrc-compliance.md`](./docs/05-hmrc-compliance.md).
- **UK GDPR**: data minimisation, encryption at rest and in transit,
  role-based access control, immutable audit log — see
  [`docs/04-security-gdpr.md`](./docs/04-security-gdpr.md).
- **Statutory payments**: SSP, SMP, SPP — see data model.

---

## License

Proprietary © 2026 Snovasys Software Solutions Ltd. All rights reserved.
