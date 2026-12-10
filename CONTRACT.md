# API Contract

This document describes the contract between the frontend (`apps/web`) and the Django API (`apps/api`).
The acceptance tests in `tests/acceptance` follow this contract exactly.

Local base URL: `http://localhost:8000`. All routes below start with `/api/`.

## Roles

A user's role is defined by the **Django group** the user belongs to:

| Group | Role | Can |
|---|---|---|
| `employee` | Employee | Create expenses; view only their own; edit and delete only their own pending expenses |
| `manager` | Manager | View all expenses; approve and reject; view the dashboard |

The command `python manage.py seed_users` creates the groups and the demo users:
`manager1`, `employee1` and `employee2`, all with the password `password123`.

## Authentication (JWT, already implemented)

Header on all protected routes: `Authorization: Bearer <access>`.

### `POST /api/auth/login/`

Body: `{"username": "...", "password": "..."}`

- `200`: `{"access": "...", "refresh": "..."}`
- `401`: invalid credentials

### `GET /api/auth/me/`

- `200`: `{"id": 1, "username": "manager1", "role": "manager"}` (`role` is `manager` or `employee`)
- `401`: no valid token

## Expenses

### Model

The model must be named `expenses.Expense` (app label `expenses`, model `Expense`). The acceptance
tests locate it with `apps.get_model("expenses", "Expense")` to simulate the approval date of
previous months (field `approved_at`). No other direct access to the model is needed by the tests.

Fields:

| Field | Type | Notes |
|---|---|---|
| `id` | integer | read-only |
| `title` | text | required |
| `description` | text | required |
| `amount` | decimal | required, greater than zero (BR02) |
| `category` | text | required |
| `requester` | integer (user id) | read-only; always the logged-in user (BR09) |
| `created_at` | datetime | read-only |
| `status` | `pending`, `approved` or `rejected` | read-only; always `pending` on creation (BR01) |
| `rejection_reason` | text or `null` | required when rejecting (BR05) |
| `approved_at` | datetime or `null` | read-only; set on approval |

`amount` can be sent and returned as a string (`"100.00"`) or as a number. The tests compare
monetary values as `Decimal`.

### Routes

| Method and route | Who can | Description | Response codes |
|---|---|---|---|
| `GET /api/expenses/` | employee (only their own), manager (all) | Lists expenses. Accepts `?status=pending\|approved\|rejected` | `200`, `401` |
| `POST /api/expenses/` | employee and manager | Creates an expense (initial status `pending`) | `201`, `400`, `401` |
| `GET /api/expenses/{id}/` | owner or manager | Detail | `200`, `401`, `403` or `404` if not the owner |
| `PATCH /api/expenses/{id}/` | owner, only if `pending` | Partial update | `200`, `400`, `403`, `409`, `401` |
| `PUT /api/expenses/{id}/` | owner, only if `pending` | Full update | `200`, `400`, `403`, `409`, `401` |
| `DELETE /api/expenses/{id}/` | owner, only if `pending` | Deletion | `200` or `204`, `400`, `403`, `409`, `401` |
| `POST /api/expenses/{id}/approve/` | manager only | Approves the expense (BR03, BR07, BR08) | `200` (or `201`), `400`/`409` (insufficient balance or decision already made), `403`, `401` |
| `POST /api/expenses/{id}/reject/` | manager only | Body `{"rejection_reason": "..."}` (required, non-empty) | `200` (or `201`), `400` (no reason or decision already made), `403`, `401` |

Notes:

- The list can be a plain list or a paginated object with the key `results`. The tests accept both formats.
- For another employee's expense, the API must respond `403` or `404` (the tests accept both).
- For state conflicts (expense already decided, insufficient budget), the API must respond `400` or `409` (the tests accept both).
- Editing or deleting an approved or rejected expense: `400`, `403` or `409`.

## Dashboard (manager only)

### `GET /api/dashboard/`

`200` response:

```json
{
  "total_requested": 5,
  "total_pending": "5000.00",
  "total_approved_month": "2500.00",
  "total_rejected": "3000.00",
  "available_balance": "7500.00"
}
```

- `total_requested`: number of expenses (all, of any status).
- `total_pending`: sum of the amounts of pending expenses.
- `total_approved_month`: sum of the amounts of approved expenses whose `approved_at` falls in the current month.
- `total_rejected`: sum of the amounts of rejected expenses.
- `available_balance`: monthly budget minus `total_approved_month`.

An employee receives `403`. Without authentication, `401`.

## Business rules

| Code | Rule |
|---|---|
| BR01 | Every expense is created as `pending`, even if the client sends another status. |
| BR02 | `amount` less than or equal to zero is invalid (`400`). |
| BR03 | Only the manager approves or rejects (`403` for an employee). |
| BR04 | An expense that is `approved` or `rejected` cannot be edited, deleted or receive a new decision. |
| BR05 | Rejection requires a non-empty `rejection_reason` (`400`). |
| BR06 | An employee cannot access other employees' expenses. |
| BR07 | Monthly budget of R$ 10,000.00. Do not approve an expense that exceeds the month's balance. |
| BR08 | Only approved expenses consume the budget, in the month they were approved (`approved_at`). |
| BR09 | All rules are enforced in the backend, regardless of the frontend. |

## Error codes (summary)

| Code | When |
|---|---|
| `400` | Validation failed or business rule violated (invalid amount, missing reason) |
| `401` | No token or invalid token |
| `403` | Wrong role (employee trying to approve, reject or access the dashboard) |
| `404` | Resource does not exist; for another employee's expense, `403` or `404` |
| `409` | State conflict (expense already decided, insufficient balance), alternative to `400` |

## Interactive documentation

With the API running, the OpenAPI schema generated by drf-spectacular is at
`/api/schema/` and the Swagger UI at `/api/docs/`. Use them as support; this file is the
reference for the contract.
