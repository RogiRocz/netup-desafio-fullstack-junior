"""Tests of the approval, rejection and immutability flow (BR04 and BR05)."""

import pytest

from acceptance_helpers import (
    DEFAULT_EXPENSE_DATA,
    EXPENSES_ROUTE,
    approve,
    create_and_approve,
    create_expense_id,
    get_expense,
    ids_from_list,
    reject,
    expense_route,
)

pytestmark = pytest.mark.workflow


def test_approve_sets_status_and_approved_at(employee1, manager, client_for):
    """BR04: approving changes the status to approved and records approved_at."""
    pk = create_expense_id(client_for(employee1))
    response = approve(client_for(manager), pk)
    assert response.status_code in (200, 201), response.data

    detail = get_expense(client_for(manager), pk).data
    assert detail["status"] == "approved"
    assert detail["approved_at"] is not None


@pytest.mark.parametrize(
    "payload",
    [{}, {"rejection_reason": ""}, {"rejection_reason": "   "}],
    ids=["missing_field", "empty", "only_spaces"],
)
def test_reject_without_reason_returns_400(employee1, manager, client_for, payload):
    """BR05: rejecting without a reason (missing, empty or blank) returns HTTP 400."""
    pk = create_expense_id(client_for(employee1))
    response = client_for(manager).post(
        f"{EXPENSES_ROUTE}{pk}/reject/", payload, format="json"
    )
    assert response.status_code == 400
    assert get_expense(client_for(manager), pk).data["status"] == "pending"


def test_reject_with_reason_works(employee1, manager, client_for):
    """BR05: rejecting with a reason changes the status to rejected and stores the reason."""
    pk = create_expense_id(client_for(employee1))
    reason = "Expense without receipt"
    response = reject(client_for(manager), pk, reason=reason)
    assert response.status_code in (200, 201), response.data

    detail = get_expense(client_for(manager), pk).data
    assert detail["status"] == "rejected"
    assert detail["rejection_reason"] == reason


@pytest.mark.required
def test_editing_approved_expense_is_forbidden(employee1, manager, client_for):
    """BR04 (required by the PDF): an approved expense cannot be edited.

    PATCH and PUT return 400, 403 or 409, and the title remains the original.
    """
    pk = create_and_approve(client_for(employee1), client_for(manager), "100.00")
    client = client_for(employee1)

    patch_response = client.patch(
        expense_route(pk), {"title": "Changed"}, format="json"
    )
    assert patch_response.status_code in (400, 403, 409)

    put_response = client.put(
        expense_route(pk), {**DEFAULT_EXPENSE_DATA, "title": "Changed"}, format="json"
    )
    assert put_response.status_code in (400, 403, 409)

    assert get_expense(client_for(manager), pk).data["title"] == DEFAULT_EXPENSE_DATA["title"]


def test_deleting_approved_expense_is_forbidden(employee1, manager, client_for):
    """BR04: an approved expense cannot be deleted (400, 403 or 409); it remains."""
    pk = create_and_approve(client_for(employee1), client_for(manager), "100.00")
    response = client_for(employee1).delete(expense_route(pk))
    assert response.status_code in (400, 403, 409)
    assert get_expense(client_for(manager), pk).status_code == 200


def test_deleting_rejected_expense_is_forbidden(employee1, manager, client_for):
    """BR04: a rejected expense cannot be deleted (400, 403 or 409); it remains."""
    pk = create_expense_id(client_for(employee1))
    assert reject(client_for(manager), pk).status_code in (200, 201)

    response = client_for(employee1).delete(expense_route(pk))
    assert response.status_code in (400, 403, 409)
    assert get_expense(client_for(manager), pk).status_code == 200


@pytest.mark.parametrize(
    "first,second",
    [
        ("approve", "approve"),
        ("approve", "reject"),
        ("reject", "approve"),
        ("reject", "reject"),
    ],
)
def test_new_decision_on_decided_expense_is_forbidden(
    employee1, manager, client_for, first, second
):
    """BR04: an approved or rejected expense does not receive a new decision (400 or 409).

    Covers approving twice, rejecting an approved one, approving a rejected one and
    rejecting twice. The final status must be that of the first decision.
    """
    client_manager = client_for(manager)
    pk = create_expense_id(client_for(employee1))

    actions = {"approve": approve, "reject": reject}
    assert actions[first](client_manager, pk).status_code in (200, 201)

    response = actions[second](client_manager, pk)
    assert response.status_code in (400, 409)

    expected_status = "approved" if first == "approve" else "rejected"
    assert get_expense(client_manager, pk).data["status"] == expected_status


def test_employee_can_edit_own_pending_expense(employee1, manager, client_for):
    """BR04 (counterpart): an employee edits their own expense while it is pending."""
    pk = create_expense_id(client_for(employee1))
    response = client_for(employee1).patch(
        expense_route(pk), {"title": "Updated title"}, format="json"
    )
    assert response.status_code == 200, response.data
    assert get_expense(client_for(manager), pk).data["title"] == "Updated title"


def test_employee_can_delete_own_pending_expense(employee1, manager, client_for):
    """BR04 (counterpart): an employee deletes their own expense while it is pending."""
    pk = create_expense_id(client_for(employee1))
    response = client_for(employee1).delete(expense_route(pk))
    assert response.status_code in (200, 204)
    assert get_expense(client_for(manager), pk).status_code == 404


def test_status_filter_in_list(employee1, manager, client_for):
    """Contract: GET /api/expenses/?status=approved returns only approved expenses."""
    client_manager = client_for(manager)
    pending = create_expense_id(client_for(employee1))
    approved = create_expense_id(client_for(employee1))
    rejected = create_expense_id(client_for(employee1))
    assert approve(client_manager, approved).status_code in (200, 201)
    assert reject(client_manager, rejected).status_code in (200, 201)

    response = client_manager.get(EXPENSES_ROUTE, {"status": "approved"})
    assert response.status_code == 200
    ids = ids_from_list(response.data)
    assert approved in ids
    assert pending not in ids
    assert rejected not in ids
