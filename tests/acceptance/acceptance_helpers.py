"""Helper functions for the acceptance tests.

They gather the API calls (by URL) and conversions used by the tests, so that
the tests for each topic stay short and readable.
"""

from datetime import timedelta
from decimal import Decimal

from django.apps import apps
from django.utils import timezone

DEFAULT_PASSWORD = "password123"

EXPENSES_ROUTE = "/api/expenses/"
DASHBOARD_ROUTE = "/api/dashboard/"

MONTHLY_BUDGET = Decimal("10000.00")

DEFAULT_EXPENSE_DATA = {
    "title": "Client lunch",
    "description": "Alignment meeting with the project client",
    "amount": "100.00",
    "category": "food",
}


def expense_route(pk):
    """URL of an expense's detail."""
    return f"{EXPENSES_ROUTE}{pk}/"


def approve_route(pk):
    """URL of the approval action of an expense."""
    return f"{EXPENSES_ROUTE}{pk}/approve/"


def reject_route(pk):
    """URL of the rejection action of an expense."""
    return f"{EXPENSES_ROUTE}{pk}/reject/"


def create_expense(client, **fields):
    """Create an expense via the API (POST) with default data, overridden by ``fields``."""
    payload = {**DEFAULT_EXPENSE_DATA, **fields}
    return client.post(EXPENSES_ROUTE, payload, format="json")


def create_expense_id(client, **fields):
    """Create an expense and return its id, validating that the creation worked."""
    response = create_expense(client, **fields)
    assert response.status_code == 201, _content(response)
    return response.data["id"]


def _content(response):
    """Readable content of a response (DRF data or raw body), for error messages."""
    return getattr(response, "data", response.content)


def get_expense(client, pk):
    """Fetch an expense by id and return the HTTP response."""
    return client.get(expense_route(pk))


def approve(client, pk):
    """Call the approval action (POST) and return the HTTP response."""
    return client.post(approve_route(pk), format="json")


def reject(client, pk, reason="Outside the expense policy"):
    """Call the rejection action (POST) with a reason and return the HTTP response."""
    return client.post(reject_route(pk), {"rejection_reason": reason}, format="json")


def create_and_approve(client_employee, client_manager, amount):
    """Create an expense for the employee with the given amount and approve it as the manager."""
    pk = create_expense_id(client_employee, amount=str(amount))
    response = approve(client_manager, pk)
    assert response.status_code in (200, 201), _content(response)
    return pk


def list_items(data):
    """Normalize a list response: accepts a plain list or a paginated object with ``results``."""
    if isinstance(data, dict) and "results" in data:
        return data["results"]
    return data


def ids_from_list(data):
    """Set of ids present in a list response."""
    return {item["id"] for item in list_items(data)}


def as_decimal(value):
    """Convert monetary values (string or number) to ``Decimal`` for exact comparison."""
    return Decimal(str(value))


def expense_model():
    """Candidate's expense model: ``expenses.Expense``.

    Used only to simulate approval dates from previous months, something the API
    does not expose for writing. Assumption documented in CONTRACT.md.
    """
    return apps.get_model("expenses", "Expense")


def previous_month_date():
    """An instant in the middle of the month before the current one (independent of the execution day)."""
    now = timezone.now()
    return now.replace(day=1, hour=12, minute=0, second=0, microsecond=0) - timedelta(days=15)
