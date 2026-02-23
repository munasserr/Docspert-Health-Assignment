# User Authentication Guide

This document covers the complete authentication layer for the Consultation Management System. It is intended for the frontend team and documents every request/response shape for signup, login, token refresh, and logout.

---

## Base URL

```
http://localhost:8000/api/v1
```

---

## Overview

Authentication is handled via **JSON Web Tokens (JWT)** using SimpleJWT. The system issues a short-lived `access` token and a long-lived `refresh` token on both signup and login. Tokens are invalidated server-side on logout, so the blacklisted refresh token will be rejected on any future use.

| Endpoint | Method | Auth Required |
|---|---|---|
| `/api/v1/auth/signup/` | POST | No |
| `/api/v1/auth/login/` | POST | No |
| `/api/v1/auth/token/refresh/` | POST | No |
| `/api/v1/auth/logout/` | POST | Yes |

---

## Signup

**POST** `/api/v1/auth/signup/`

Creates a new user account and immediately returns a valid token pair so the user does not need to make a separate login request.

```json
// Request body
{
  "username": "john_doe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "password": "SecurePassword123!",
  "password_confirm": "SecurePassword123!"
}
```

> `email`, `first_name`, and `last_name` are optional. `username`, `password`, and `password_confirm` are required.

```json
// 201 Created — Response body
{
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com"
  },
  "access": "eyJhbGciOiJIUzI1NiIsInR5...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5..."
}
```

**Validation errors:**

```json
// 400 — Username already taken
{
  "username": ["A user with that username already exists."]
}

// 400 — Passwords do not match
{
  "password_confirm": ["Passwords do not match."]
}

// 400 — Password too simple (Django password validators)
{
  "password": ["This password is too common."]
}
```

---

## Login

**POST** `/api/v1/auth/login/`

Authenticates an existing user and returns a fresh token pair.

```json
// Request body
{
  "username": "john_doe",
  "password": "SecurePassword123!"
}
```

```json
// 200 OK — Response body
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5..."
}
```

```json
// 401 Unauthorized — Wrong credentials
{
  "detail": "No active account found with the given credentials"
}
```

---

## Refresh Access Token

**POST** `/api/v1/auth/token/refresh/`

Exchanges a valid refresh token for a new access token. Because `ROTATE_REFRESH_TOKENS` is enabled, **a new refresh token is also returned** and the old one is automatically blacklisted. The frontend must store the new refresh token from this response.

```json
// Request body
{
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5..."
}
```

```json
// 200 OK — Response body
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5..."
}
```

```json
// 401 — Refresh token is expired or blacklisted
{
  "detail": "Token is invalid or expired",
  "code": "token_not_valid"
}
```

> **Important:** Always replace both tokens in storage when you receive new ones from this endpoint.

---

## Logout

**POST** `/api/v1/auth/logout/`

Requires authentication. Blacklists the submitted refresh token server-side, making it permanently invalid. The user's access token will continue to work until its natural expiry (1 day). The frontend should delete both tokens from local storage immediately.

**Headers:**
```
Authorization: Bearer <access_token>
```

```json
// Request body
{
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5..."
}
```

```json
// 204 No Content — Logout successful
(empty body)
```

```json
// 400 Bad Request — Token already invalidated or malformed
{
  "detail": "Token is invalid or has already been invalidated."
}
```

```json
// 401 Unauthorized — No valid access token in header
{
  "detail": "Authentication credentials were not provided."
}
```

---

## Recommended Token Storage

Store both tokens in `httpOnly` cookies where possible, or in browser `localStorage` as a minimum. On logout, always:
1. Call `POST /auth/logout/` with the refresh token.
2. Delete both tokens from local storage regardless of the response.

---

## Token Lifetimes

| Token | Lifetime |
|---|---|
| Access Token | 1 day |
| Refresh Token | 7 days |

---

## Automated Token Cleanup

The backend runs a scheduled Celery Beat task every 24 hours that purges all expired tokens from the database. This keeps the `outstanding_tokens` and `blacklisted_tokens` tables lean and prevents unbounded table growth over time. No frontend action is required for this.
