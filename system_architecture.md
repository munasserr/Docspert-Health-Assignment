# Consultation Management System Architecture

## Overview
This document outlines the architectural patterns and design decisions in the Consultation Management System backend. The guiding principle throughout is clean separation of concerns — each layer has a single, well-defined responsibility.

---

## Application Domains

The codebase is split into four distinct Django apps, each owning its domain completely:

| App | Responsibility |
|---|---|
| `core` | Project settings, URL orchestration, Celery config, pagination |
| `users` | Authentication — signup, login, logout, token lifecycle |
| `patients` | Patient data management |
| `consultations` | Consultation records and AI summary generation |

---

## Directory Structure

Every app follows the same internal structure:

```
[app_name]/
    models.py
    urls.py
    tasks.py              (where applicable)
    admin.py
    api/
        views/
            [entity].py
        serializers/
            [entity].py
    services/             (where applicable)
        [category]/
            [service].py
```

This enforces a strict separation between the API presentation layer (`api/`), the business/integration logic (`services/`), and async work (`tasks.py`).

---

## Authentication Layer

JWT-based authentication is handled entirely within the `users` app using `rest_framework_simplejwt`.

- **Signup:** Creates a Django `auth.User` and returns tokens immediately.
- **Login:** Standard credential check, returns token pair.
- **Logout:** Blacklists the submitted refresh token via the `token_blacklist` extension. Once blacklisted, that token is permanently rejected.
- **Token rotation:** `ROTATE_REFRESH_TOKENS` is enabled — every token refresh call issues a brand new refresh token and invalidates the old one.
- **Automated cleanup:** A Celery Beat task runs daily to purge expired records from the `outstanding_tokens` and `blacklisted_tokens` tables, preventing unbounded DB growth.

---

## Presentation Layer (API)

- All endpoints are class-based — `ModelViewSet` for standard CRUD, `generics.CreateAPIView` for signup, `APIView` for logout.
- **Serializers** enforce all validation and decouple the DB model from the API surface.
- **Throttling:** 1000 req/day for authenticated users, 100/day for anonymous.
- **Pagination:** Custom `StandardResultsPagination` class adds `total_pages` to every list response. Controllable per-request via `?page_size=`.
- **Filtering:** `django_filters` enables clean `?patient=<id>` filtering on consultations.

---

## Service Layer

Logic that goes beyond simple CRUD lives in `services/`. The OpenAI integration inside `consultations/services/ai/openai_service.py` is the primary example — it encapsulates the system prompt, message building, API call, and mock fallback completely away from the view or the task.

This pattern keeps tasks and views thin and makes external integrations easy to swap or mock.

---

## Asynchronous Task Handling

Two categories of background work:

1. **AI Summary Generation (`consultations/tasks.py`):** Triggered by the `generate-summary` endpoint. Dispatched via `.delay()` to Redis. The Celery worker calls the AI service and writes the result to the DB. The endpoint returns `202 Accepted` immediately.

2. **Expired Token Cleanup (`users/tasks.py`):** Scheduled via `CELERY_BEAT_SCHEDULE` to run every 24 hours. Calls Django's built-in `flushexpiredtokens` management command.

---

## Error Handling Philosophy

Errors are handled at the layer that owns the failure:

- **Serializer layer:** Validation errors surface automatically as `400 Bad Request` with field-level detail.
- **View layer:** `get_object()` raises `404` automatically. The `generate-summary` action adds a `409 Conflict` guard when a summary already exists.
- **Service layer:** The OpenAI client wraps the API call in an `OpenAIError` catch and falls back to the structured mock, ensuring the Celery task always completes without crashing.
- **Auth layer:** `TokenError` in the logout view handles already-invalidated tokens explicitly with a `400`.

No defensive wrapping exists for operations that DRF or Django already handle correctly.

---

## Infrastructure

| Service | Technology |
|---|---|
| Web server | Django + Gunicorn |
| Database | PostgreSQL |
| Message broker | Redis |
| Task worker | Celery Worker |
| Periodic tasks | Celery Beat |
| API docs | drf-yasg (Swagger + ReDoc) |
| Containerization | Docker + Docker Compose |
