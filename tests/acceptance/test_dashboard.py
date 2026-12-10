"""Tests of the manager dashboard indicators (GET /api/dashboard/).

Contract: ``total_requested`` is the number of expenses; the other fields are
monetary values: ``total_pending``, ``total_approved_month``,
``total_rejected`` and ``available_balance`` (monthly budget minus the amount
approved in the current month).
"""

import pytest

from acceptance_helpers import (
    DASHBOARD_ROUTE,
    MONTHLY_BUDGET,
    as_decimal,
    create_and_approve,
    create_expense_id,
    expense_model,
    previous_month_date,
    reject,
)

pytestmark = pytest.mark.dashboard


def test_dashboard_with_seeded_scenario(employee1, employee2, manager, client_for):
    """Scenario: 5 expenses across two employees.

    - employee1: 1000 pending; 2000 approved; 3000 rejected
    - employee2: 500 approved; 4000 pending

    Expected: total_requested=5, total_pending=5000, total_approved_month=2500,
    total_rejected=3000 and available_balance=7500.
    """
    client_e1 = client_for(employee1)
    client_e2 = client_for(employee2)
    client_manager = client_for(manager)

    create_expense_id(client_e1, amount="1000.00")
    create_and_approve(client_e1, client_manager, "2000.00")
    rejected = create_expense_id(client_e1, amount="3000.00")
    assert reject(client_manager, rejected, "Not authorized").status_code in (200, 201)
    create_and_approve(client_e2, client_manager, "500.00")
    create_expense_id(client_e2, amount="4000.00")

    response = client_manager.get(DASHBOARD_ROUTE)
    assert response.status_code == 200, response.data
    data = response.data

    assert data["total_requested"] == 5
    assert as_decimal(data["total_pending"]) == as_decimal("5000.00")
    assert as_decimal(data["total_approved_month"]) == as_decimal("2500.00")
    assert as_decimal(data["total_rejected"]) == as_decimal("3000.00")
    assert as_decimal(data["available_balance"]) == as_decimal("7500.00")


def test_dashboard_without_expenses(manager, client_for):
    """Without expenses: zero count, zero values and balance equal to the monthly budget."""
    response = client_for(manager).get(DASHBOARD_ROUTE)
    assert response.status_code == 200, response.data
    data = response.data

    assert data["total_requested"] == 0
    assert as_decimal(data["total_pending"]) == as_decimal("0")
    assert as_decimal(data["total_approved_month"]) == as_decimal("0")
    assert as_decimal(data["total_rejected"]) == as_decimal("0")
    assert as_decimal(data["available_balance"]) == MONTHLY_BUDGET


def test_dashboard_ignores_previous_month_approvals(employee1, manager, client_for):
    """BR08: an approval from a previous month does not enter total_approved_month nor reduce the balance."""
    client_e1 = client_for(employee1)
    client_manager = client_for(manager)

    old = create_and_approve(client_e1, client_manager, "1500.00")
    expense_model().objects.filter(pk=old).update(approved_at=previous_month_date())

    response = client_manager.get(DASHBOARD_ROUTE)
    assert response.status_code == 200, response.data
    assert as_decimal(response.data["total_approved_month"]) == as_decimal("0")
    assert as_decimal(response.data["available_balance"]) == MONTHLY_BUDGET


def test_dashboard_balance_reflects_current_month_approval(employee1, manager, client_for):
    """BR07/BR08: an approval in the current month reduces available_balance by the approved amount."""
    client_e1 = client_for(employee1)
    client_manager = client_for(manager)

    create_and_approve(client_e1, client_manager, "1234.56")
    response = client_manager.get(DASHBOARD_ROUTE)
    assert response.status_code == 200, response.data
    assert as_decimal(response.data["total_approved_month"]) == as_decimal("1234.56")
    assert as_decimal(response.data["available_balance"]) == as_decimal("8765.44")
