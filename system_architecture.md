# Consultation Management System Architecture

## Overview
This document outlines the architectural patterns and design decisions employed in building the backend for the Consultation Management System. The primary goal is to maintain a professional, clean, and easily maintainable codebase using separation of concerns, typical of a mid-to-senior level backend system.

## Domain-Driven Structure
The application employs modular "apps" based on distinct domain boundaries: `patients` and `consultations`.

Inside every core app, the structure is deliberately split into separate layers instead of putting everything into single `views.py` or `serializers.py` files:

```
[app_name]/
    models.py             # Database definitions
    urls.py               # App-specific routing
    tasks.py              # Celery background tasks
    api/                  # Presentation layer
        __init__.py
        views/            # ViewSets and APIs
            __init__.py
            [entity].py
        serializers/       # Data validation & serialization
            __init__.py
            [entity].py
    services/              # Business logic & integrations
        __init__.py
        [category]/        # e.g., ai, helpers
            __init__.py
            [service].py
```

## Presentation Layer (API)
- **Django Rest Framework (DRF):** Utilized for fast API development. Core operations (CRUD) utilize standard `ModelViewSet` combined with `DefaultRouter` for automatic URL generation.
- **Serializers:** Enforce validation rules and decouple internal database structures from API representation (e.g., exposing `id`, parsing foreign keys implicitly).
- **Authentication:** `rest_framework_simplejwt` guarantees stateless secure endpoints. All primary endpoints leverage `IsAuthenticated`.
- **Filtering & Pagination:** `django_filters` provides clean URL param-based filtering (e.g., `/consultations/?patient=1`) while standard DRF pagination controls data sizes (default 10 per page).

## Business Logic & Services Layer
Complex integrations and business logics belong strictly to the `services/` directory inside apps to prevent "fat views". 
- For example, the interaction with external APIs like OpenAI is encapsulated to keep views clean.

## Asynchronous Task Handling
- **Celery & Redis:** Heavy operations that do not need to block the immediate HTTP response curve—such as AI summary generation—are pushed to background Celery workers.
- The `generate-summary` endpoint responds with a `202 Accepted` status along with the tracked initial object, indicating the system has dispatched a worker task to hit the AI service and augment the database record later.

## Environment Variables
Hardcoded secrets are entirely avoided via `django-environ`. Configurations like the DB connection strings and Open AI API keys are dynamically injected at runtime.
