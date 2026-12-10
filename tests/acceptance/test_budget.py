"""Monthly budget tests (BR07 and BR08).

Monthly budget of R$ 10,000.00. Only approved expenses consume the budget, in the
month of approval (field ``approved_at``).
"""

import pytest

from acceptance_helpers import (
    MONTHLY_BUDGET,
    approve,
    create_and_approve,
    create_expense_id,
    get_expense,
    previous_month_date,
    expense_model,
    reject,
)

pytestmark = pytest.mark.budget


@pytest.mark.required
def test_approving_above_balance_is_forbidden(employee1, manager, client_for):
    """BR07 (required by the PDF): do not approve an expense above the available balance.

    With the whole budget available, approving R$ 10,000.01 returns 400 or 409
    and the expense remains pending.
    """
    pk = create_expense_id(client_for(employee1), amount="10000.01")
    response = approve(client_for(manager), pk)
    assert response.status_code in (400, 409)
    assert get_expense(client_for(manager), pk).data["status"] == "pending"


def test_approving_exact_balance_is_allowed(employee1, manager, client_for):
    """BR07 (limit): approving exactly the remaining balance (R$ 10,000.00) is allowed."""
    pk = create_expense_id(client_for(employee1), amount=str(MONTHLY_BUDGET))
    response = approve(client_for(manager), pk)
    assert response.status_code in (200, 201), response.data
    assert get_expense(client_for(manager), pk).data["status"] == "approved"


def test_sum_of_approvals_respects_the_cap(employee1, manager, client_for):
    """BR07/BR08: the sum of the month's approvals does not exceed the budget.

    Approves 4000 and 4000 (remaining balance 2000). Approving 2001 must fail,
    2000 must work (total 10000), and any additional amount must fail.
    """
    client_employee = client_for(employee1)
    client_manager = client_for(manager)

    create_and_approve(client_employee, client_manager, "4000.00")
    create_and_approve(client_employee, client_manager, "4000.00")

    above = create_expense_id(client_employee, amount="2001.00")
    assert approve(client_manager, above).status_code in (400, 409)

    at_limit = create_expense_id(client_employee, amount="2000.00")
    assert approve(client_manager, at_limit).status_code in (200, 201)

    beyond = create_expense_id(client_employee, amount="0.01")
    assert approve(client_manager, beyond).status_code in (400, 409)


def test_pending_and_rejected_do_not_consume_budget(employee1, manager, client_for):
    """BR08: pending and rejected expenses do not consume the budget.

    Creates 9000 pending and 9000 rejected. Afterwards, approving 10000 must work.
    """
    client_employee = client_for(employee1)
    client_manager = client_for(manager)

    create_expense_id(client_employee, amount="9000.00")

    rejected = create_expense_id(client_employee, amount="9000.00")
    assert reject(client_manager, rejected).status_code in (200, 201)

    target = create_expense_id(client_employee, amount=str(MONTHLY_BUDGET))
    response = approve(client_manager, target)
    assert response.status_code in (200, 201), response.data


def test_previous_month_approvals_do_not_consume_budget(employee1, manager, client_for):
    """BR08: approvals from a previous month do not consume the current month's budget.

    Approves 10000 and then moves ``approved_at`` to the previous month (via ORM,
    since the API does not allow it). A new approval of 10000 in the current month must work.
    """
    client_employee = client_for(employee1)
    client_manager = client_for(manager)

    old = create_and_approve(client_employee, client_manager, str(MONTHLY_BUDGET))
    expense_model().objects.filter(pk=old).update(approved_at=previous_month_date())

    new = create_expense_id(client_employee, amount=str(MONTHLY_BUDGET))
    response = approve(client_manager, new)
    assert response.status_code in (200, 201), response.data


def test_approved_amount_with_cents_respects_balance(employee1, manager, client_for):
    """BR07 (precision): the balance is computed with cents, without rounding to an integer.

    Approves 9999.99 (remaining balance 0.01). Approving 0.02 must fail and approving 0.01 must work.
    """
    client_employee = client_for(employee1)
    client_manager = client_for(manager)

    create_and_approve(client_employee, client_manager, "9999.99")

    overflow = create_expense_id(client_employee, amount="0.02")
    assert approve(client_manager, overflow).status_code in (400, 409)

    exact = create_expense_id(client_employee, amount="0.01")
    assert approve(client_manager, exact).status_code in (200, 201)
