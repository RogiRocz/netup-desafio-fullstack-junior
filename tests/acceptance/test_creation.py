"""Expense creation tests (BR01, BR02 and BR09)."""

from decimal import Decimal

import pytest

from acceptance_helpers import EXPENSES_ROUTE, create_expense, get_expense

pytestmark = pytest.mark.creation


def test_initial_status_is_always_pending(employee1, client_for):
    """BR01: the expense is always created as pending, even if the client sends status=approved.

    Expects HTTP 201 and ``status == "pending"`` in the response.
    """
    response = create_expense(client_for(employee1), status="approved")
    assert response.status_code == 201, response.data
    assert response.data["status"] == "pending"


@pytest.mark.parametrize("amount", ["0", "0.00", "-1.00", "-250.50"])
def test_zero_or_negative_amount_is_rejected(employee1, client_for, amount):
    """BR02: an amount less than or equal to zero is forbidden, returning HTTP 400."""
    response = create_expense(client_for(employee1), amount=amount)
    assert response.status_code == 400


def test_minimum_positive_amount_is_accepted(employee1, client_for):
    """BR02 (counterpart): the smallest positive amount with cents is accepted."""
    response = create_expense(client_for(employee1), amount="0.01")
    assert response.status_code == 201, response.data
    assert Decimal(str(response.data["amount"])) == Decimal("0.01")


def test_requester_is_always_the_logged_in_user(employee1, employee2, client_for):
    """BR09: the requester is the authenticated user, even if the client sends another requester.

    Expects HTTP 201 and ``requester`` equal to the id of the logged-in employee.
    """
    response = create_expense(client_for(employee1), requester=employee2.id)
    assert response.status_code == 201, response.data
    assert response.data["requester"] == employee1.id


def test_create_without_authentication_returns_401(anonymous_client):
    """Contract: creating an expense requires authentication (HTTP 401)."""
    response = anonymous_client.post(EXPENSES_ROUTE, {}, format="json")
    assert response.status_code == 401
