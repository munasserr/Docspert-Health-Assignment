# Consultation Management System

A production-ready mini Consultation Management System built as part of a technical assignment. The system allows managing patients, creating medical consultations, and generating AI-powered clinical summaries using OpenAI's GPT-4o-mini model — all backed by async task processing via Celery.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend framework | Django 5.2 + Django REST Framework |
| Authentication | SimpleJWT |
| Background tasks | Celery + Redis |
| Database | PostgreSQL |
| API docs | drf-yasg (Swagger / ReDoc) |
| AI integration | OpenAI API (`gpt-4o-mini`) |
| Containerization | Docker + Docker Compose |

---

## Prerequisites

- [Docker](https://www.docker.com/)
- [Docker Compose](https://docs.docker.com/compose/)

---

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/munasserr/Docspert-Health-Assignment.git
cd Docspert-Health-Assignment
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
```

Open `.env` and fill in your values. The only required change for full AI functionality is setting a real `OPENAI_API_KEY`. Without it, the system will use a structured mock fallback automatically.

### 3. Build and Start All Services

```bash
docker-compose up --build -d
```

This starts four services in parallel:
- `db` — PostgreSQL database
- `redis` — Message broker for Celery
- `django-web` — The main API server
- `celery-worker` — Background task processor
- `celery-beat` — Periodic task scheduler

### 4. Run Database Migrations

```bash
docker-compose exec django-web python manage.py migrate
```

### 5. Create a Superuser

Create an admin account for the Django Admin panel and to generate the initial JWT tokens for testing.

```bash
docker-compose exec django-web python manage.py createsuperuser
```

Follow the prompts to set a username, email, and password.

### 6. Access the Services

| Service | URL |
|---|---|
| API Base | `http://localhost:8000/api/v1/` |
| Swagger UI | `http://localhost:8000/swagger/` |
| ReDoc | `http://localhost:8000/redoc/` |
| Admin Panel | `http://localhost:8000/admin/` |

---

## Running Backend and Frontend

### Backend
The backend starts automatically when you run `docker-compose up`. No separate step is needed.

### Frontend
> **Note:** The frontend is maintained in a separate repository. Please refer to the [Frontend Repository](https://github.com/munasserr/Docspert-Health-Assignment-Frontend) for setup instructions.

Once running, point the frontend's base API URL to `http://localhost:8000/api/v1/`. Full integration details are in [`frontend_integration_guide.md`](./frontend_integration_guide.md).

---

## Assumptions Made

1. **User model is the default Django `auth.User`.** No custom user model was introduced to keep the scope clean. Superusers created via `createsuperuser` serve as the authenticated actors for the API.
2. **A consultation belongs to a patient, not to a doctor/user account.** The assignment did not specify a doctor entity, so consultations are linked to `Patient` objects only.
3. **AI summary generation is asynchronous by design.** The `generate-summary` endpoint returns a `202 Accepted` immediately and the summary is saved to the database once the background Celery task completes. The frontend is expected to poll for the updated consultation.
4. **If no valid OpenAI API key is provided**, the system falls back to a structured mock summary instead of returning an error. This ensures the system remains fully functional in development environments without an API key.
5. **`diagnosis` is modeled as an optional free-text field.** No coded diagnosis system (ICD-10, etc.) was implemented as the specification described it as a simple `TextField`.
6. **CORS is fully open** (`CORS_ALLOW_ALL_ORIGINS = True`) to allow any frontend origin to connect during development. This should be tightened in production.

---

## Environment Variables Reference

| Variable | Description | Example |
|---|---|---|
| `SECRET_KEY` | Django secret key | `django-insecure-...` |
| `DEBUG` | Debug mode | `True` |
| `ALLOWED_HOSTS` | Comma-separated allowed hosts | `*` |
| `DATABASE_URL` | PostgreSQL connection string | `postgres://user:pass@host/db` |
| `CELERY_BROKER_URL` | Redis broker URL | `redis://redis:6379/0` |
| `CELERY_RESULT_BACKEND` | Redis result backend URL | `redis://redis:6379/0` |
| `OPENAI_API_KEY` | OpenAI API key | `sk-...` |
