# Job Portal Backend API

A RESTful Job Recruitment Platform backend built with **FastAPI**, **PostgreSQL**, and **SQLAlchemy**. Designed with modular architecture, JWT authentication, Role-Based Access Control (RBAC), dynamic search & pagination, and automated Pytest integration tests.

## Tech Stack
- **Framework:** FastAPI (Python 3.13)
- **Database & ORM:** PostgreSQL, SQLAlchemy 2.0, Psycopg 3
- **Validation & Config:** Pydantic v2, Pydantic Settings
- **Authentication & Security:** OAuth2 Password Flow, PyJWT, Argon2 (`pwdlib`)
- **Testing:** Pytest, FastAPI `TestClient` (isolated in-memory SQLite)

## Key Features
- **Authentication & Security:** User registration with Argon2 password hashing, email normalization, JWT token generation, and protected routes.
- **Role-Based Access Control (RBAC):**
  - **Applicant:** Browse/search jobs, apply with cover letter & resume link (duplicate applications prevented via DB unique constraint), track application status.
  - **Employer:** Post, update (`PATCH`), and delete their own job vacancies; review applicants and update application status (`pending`, `reviewed`, `shortlisted`, `rejected`, `accepted`).
  - **Admin:** View platform analytics, filter users by role, and activate/suspend user accounts.
- **Dynamic Search & Pagination:** Case-insensitive keyword search (`ILIKE`), location/job-type/salary filtering, and offset-based pagination with metadata.
- **Automated Integration Tests:** Full end-to-end test suite covering auth, RBAC enforcement, job CRUD, and application workflows.

## Project Structure
```text
job-portal-backend/
├── app/
│   ├── core/
│   │   └── security.py          # Argon2 hashing & JWT creation/verification
│   ├── dependencies/
│   │   └── auth.py              # get_current_user & require_role RBAC guards
│   ├── models/
│   │   ├── user.py              # User model & UserRole enum
│   │   ├── job.py               # Job model (FK -> users.id)
│   │   └── application.py       # Application association model (UniqueConstraint)
│   ├── routers/
│   │   ├── auth.py              # /auth/register, /auth/login, /auth/me
│   │   ├── users.py             # /users/me profile & password change
│   │   ├── jobs.py              # /jobs CRUD, search, filtering & pagination
│   │   ├── applications.py      # /applications apply, history & employer review
│   │   └── admin.py             # /admin stats & user moderation
│   ├── schemas/                 # Pydantic request/response contracts
│   ├── config.py                # Pydantic Settings environment loader
│   ├── database.py              # SQLAlchemy engine, SessionLocal & get_db
│   └── main.py                  # FastAPI app, CORS, exception handlers & routers
├── tests/
│   ├── conftest.py              # Isolated SQLite test DB & TestClient fixtures
│   ├── test_auth.py
│   └── test_jobs_and_applications.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md