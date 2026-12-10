"""Tests of permissions by role and by expense owner (BR03 and BR06).

For access denied to another employee's expense, the contract accepts HTTP 403 or 404.
"""

import pytest

from acceptance_helpers import (
    DASHBOARD_ROUTE,
    EXPENSES_ROUTE,
    approve,
    create_expense_id,
    expense_route,
    get_expense,
    ids_from_list,
    reject,
)

pytestmark = pytest.mark.permissions


@pytest.mark.required
def test_employee_cannot_approve_expense(employee1, manager, client_for):
    """BR03 (required by the PDF): only the manager approves expenses.

    An employee who tries to approve receives HTTP 403 and the expense remains pending.
    """
    pk = create_expense_id(client_for(employee1))
    response = approve(client_for(employee1), pk)
    assert response.status_code == 403
    assert get_expense(client_for(manager), pk).data["status"] == "pending"


@pytest.mark.required
def test_employee_cannot_reject_expense(employee1, manager, client_for):
    """BR03 (required by the PDF): only the manager rejects expenses.

    An employee who tries to reject receives HTTP 403 and the expense remains pending.
    """
    pk = create_expense_id(client_for(employee1))
    response = reject(client_for(employee1), pk)
    assert response.status_code == 403
    assert get_expense(client_for(manager), pk).data["status"] == "pending"


def test_employee_does_not_see_others_expenses_in_list(
    employee1, employee2, client_for
):
    """BR06: the employee's list contains only their own expenses."""
    mine = create_expense_id(client_for(employee1))
    theirs = create_expense_id(client_for(employee2))

    response = client_for(employee1).get(EXPENSES_ROUTE)
    assert response.status_code == 200
    ids = ids_from_list(response.data)
    assert mine in ids
    assert theirs not in ids


def test_employee_cannot_access_others_expense_by_id(
    employee1, employee2, client_for
):
    """BR06: fetching another employee's expense by id returns 403 or 404."""
    theirs = create_expense_id(client_for(employee2))
    response = client_for(employee1).get(expense_route(theirs))
    assert response.status_code in (403, 404)


def test_employee_cannot_edit_others_expense(
    employee1, employee2, manager, client_for
):
    """BR06: editing another employee's expense returns 403 or 404 and nothing changes."""
    theirs = create_expense_id(client_for(employee2), title="Original title")
    response = client_for(employee1).patch(
        expense_route(theirs), {"title": "Changed improperly"}, format="json"
    )
    assert response.status_code in (403, 404)
    assert get_expense(client_for(manager), theirs).data["title"] == "Original title"


def test_employee_cannot_delete_others_expense(
    employee1, employee2, manager, client_for
):
    """BR06: deleting another employee's expense returns 403 or 404 and the expense remains."""
    theirs = create_expense_id(client_for(employee2))
    response = client_for(employee1).delete(expense_route(theirs))
    assert response.status_code in (403, 404)
    assert get_expense(client_for(manager), theirs).status_code == 200


def test_manager_sees_all_expenses(employee1, employee2, manager, client_for):
    """BR06 (counterpart): the manager sees the expenses of all employees."""
    from_one = create_expense_id(client_for(employee1))
    from_two = create_expense_id(client_for(employee2))

    response = client_for(manager).get(EXPENSES_ROUTE)
    assert response.status_code == 200
    ids = ids_from_list(response.data)
    assert {from_one, from_two} <= ids


def test_employee_cannot_access_dashboard(employee1, client_for):
    """Contract: the dashboard is exclusive to the manager (HTTP 403 for an employee)."""
    response = client_for(employee1).get(DASHBOARD_ROUTE)
    assert response.status_code == 403


def test_unauthenticated_list_returns_401(anonymous_client):
    """Contract: without an Authorization header the expense list returns HTTP 401."""
    response = anonymous_client.get(EXPENSES_ROUTE)
    assert response.status_code == 401
