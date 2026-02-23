# Frontend Integration Guide — Consultation Management System

This document is the single source of truth for the frontend team to integrate against the Consultation Management System backend. It covers every endpoint, expected request shapes, exact response bodies, filtering, pagination, error formats, and the async AI summary flow.

---

## Base URL

```
http://localhost:8000/api/v1
```

> In production, replace `localhost:8000` with your deployed domain.

---

## Authentication

The API is fully protected by JWT (JSON Web Tokens). Every request to a protected endpoint must include a valid `Authorization` header.

### Obtain Tokens

**POST** `/api/v1/token/`

```json
// Request body
{
  "username": "admin",
  "password": "yourpassword"
}
```

```json
// 200 OK — Response body
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5..."
}
```

- The `access` token is valid for **1 day**.
- The `refresh` token is valid for **7 days**.

### Refresh Access Token

**POST** `/api/v1/token/refresh/`

```json
// Request body
{
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5..."
}
```

```json
// 200 OK — Response body
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5..."
}
```

### Attaching the Token to Requests

Every protected request must include this header:

```
Authorization: Bearer <access_token>
```

### Authentication Error Response

```json
// 401 Unauthorized
{
  "detail": "Given token not valid for any token type",
  "code": "token_not_valid"
}
```

---

## Pagination

All list endpoints return a paginated response using the following consistent envelope:

```json
{
  "count": 42,
  "total_pages": 5,
  "next": "http://localhost:8000/api/v1/patients/?page=3",
  "previous": "http://localhost:8000/api/v1/patients/?page=1",
  "results": [ ... ]
}
```

**Pagination query parameters:**
| Parameter | Default | Max | Description |
|---|---|---|---|
| `page` | 1 | — | Page number |
| `page_size` | 10 | 100 | Number of results per page |

Example: `GET /api/v1/consultations/?page=2&page_size=20`

---

## Throttling

Authenticated users are limited to **1000 requests/day**. If exceeded:

```json
// 429 Too Many Requests
{
  "detail": "Request was throttled. Expected available in 86400 seconds."
}
```

---

## Patients

### List All Patients

**GET** `/api/v1/patients/`

```json
// 200 OK — Response body
{
  "count": 2,
  "total_pages": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 2,
      "full_name": "Jane Smith",
      "date_of_birth": "1990-05-14",
      "email": "jane.smith@example.com"
    },
    {
      "id": 1,
      "full_name": "John Doe",
      "date_of_birth": "1985-03-22",
      "email": "john.doe@example.com"
    }
  ]
}
```

---

### Create a Patient

**POST** `/api/v1/patients/`

```json
// Request body
{
  "full_name": "John Doe",
  "date_of_birth": "1985-03-22",
  "email": "john.doe@example.com"
}
```

```json
// 201 Created — Response body
{
  "id": 1,
  "full_name": "John Doe",
  "date_of_birth": "1985-03-22",
  "email": "john.doe@example.com"
}
```

**Validation error — duplicate email:**
```json
// 400 Bad Request
{
  "email": ["patient with this email already exists."]
}
```

**Validation error — missing required field:**
```json
// 400 Bad Request
{
  "full_name": ["This field is required."],
  "date_of_birth": ["This field is required."]
}
```

---

### Retrieve a Single Patient

**GET** `/api/v1/patients/{id}/`

```json
// 200 OK — Response body
{
  "id": 1,
  "full_name": "John Doe",
  "date_of_birth": "1985-03-22",
  "email": "john.doe@example.com"
}
```

```json
// 404 Not Found
{
  "detail": "No Patient matches the given query."
}
```

---

## Consultations

### List All Consultations

**GET** `/api/v1/consultations/`

```json
// 200 OK — Response body
{
  "count": 1,
  "total_pages": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "patient": {
        "id": 1,
        "full_name": "John Doe",
        "date_of_birth": "1985-03-22",
        "email": "john.doe@example.com"
      },
      "symptoms": "Persistent headache, dizziness, mild nausea for 3 days.",
      "diagnosis": "Tension-type headache",
      "created_at": "2026-02-22T20:14:00Z",
      "ai_summary": null
    }
  ]
}
```

> `ai_summary` will be `null` until the AI background task completes.

---

### Filter Consultations by Patient

**GET** `/api/v1/consultations/?patient={patient_id}`

Example: `GET /api/v1/consultations/?patient=1`

Returns the same paginated envelope above, but results are scoped to the given patient only.

---

### Create a Consultation

**POST** `/api/v1/consultations/`

```json
// Request body — diagnosis is optional
{
  "patient_id": 1,
  "symptoms": "Persistent headache, dizziness, mild nausea for 3 days.",
  "diagnosis": "Tension-type headache"
}
```

```json
// 201 Created — Response body
{
  "id": 1,
  "patient": {
    "id": 1,
    "full_name": "John Doe",
    "date_of_birth": "1985-03-22",
    "email": "john.doe@example.com"
  },
  "symptoms": "Persistent headache, dizziness, mild nausea for 3 days.",
  "diagnosis": "Tension-type headache",
  "created_at": "2026-02-22T20:14:00Z",
  "ai_summary": null
}
```

**Validation error — invalid patient:**
```json
// 400 Bad Request
{
  "patient_id": ["Invalid pk \"99\" - object does not exist."]
}
```

**Validation error — missing symptoms:**
```json
// 400 Bad Request
{
  "symptoms": ["This field is required."]
}
```

---

### Retrieve a Single Consultation

**GET** `/api/v1/consultations/{id}/`

```json
// 200 OK — Response body (after AI summary is generated)
{
  "id": 1,
  "patient": {
    "id": 1,
    "full_name": "John Doe",
    "date_of_birth": "1985-03-22",
    "email": "john.doe@example.com"
  },
  "symptoms": "Persistent headache, dizziness, mild nausea for 3 days.",
  "diagnosis": "Tension-type headache",
  "created_at": "2026-02-22T20:14:00Z",
  "ai_summary": "**Clinical Consultation Summary**\n\n**Presenting Symptoms:**\nThe patient presents with a persistent headache, dizziness, and mild nausea spanning three days.\n\n**Assessment:**\nThe clinical presentation is consistent with a tension-type headache, as diagnosed by the attending physician...\n\n**Recommended Next Steps:**\n...\n\n**Summary:**\n..."
}
```

---

### Generate AI Summary

**POST** `/api/v1/consultations/{id}/generate-summary/`

No request body required.

```json
// 202 Accepted — Response body
// Returns the current state of the consultation at dispatch time.
// ai_summary will still be null here — the background task hasn't run yet.
{
  "id": 1,
  "patient": {
    "id": 1,
    "full_name": "John Doe",
    "date_of_birth": "1985-03-22",
    "email": "john.doe@example.com"
  },
  "symptoms": "Persistent headache, dizziness, mild nausea for 3 days.",
  "diagnosis": "Tension-type headache",
  "created_at": "2026-02-22T20:14:00Z",
  "ai_summary": null
}
```

**If a summary already exists:**
```json
// 409 Conflict
{
  "detail": "A summary already exists for this consultation."
}
```

**Frontend Polling Strategy:**
1. On receiving `202`, show a loading or "Generating..." indicator in the UI.
2. Poll `GET /api/v1/consultations/{id}/` every 3–5 seconds.
3. When `ai_summary` is no longer `null`, display it and stop polling.

---

## API Documentation (Swagger)

The full, interactive API documentation is available at:

- **Swagger UI:** `http://localhost:8000/swagger/`
- **ReDoc:** `http://localhost:8000/redoc/`

Both are publicly accessible and do not require authentication to browse.
