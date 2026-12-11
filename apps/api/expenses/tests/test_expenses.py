from datetime import timedelta
from decimal import Decimal

import pytest
from accounts.models import EmployeeUser, ManagerUser, SystemUser
from accounts.roles import ROLE_EMPLOYEE, ROLE_MANAGER
from django.contrib.auth.models import Group, User
from django.utils import timezone
from rest_framework.test import APIRequestFactory

from expenses.exceptions import (
    BudgetExceededError,
    BusinessRuleException,
    ExpenseStateConflictError,
    MissingRejectionReasonError,
)
from expenses.models import Expense
from expenses.pagination import StandardMetaPagination
from expenses.serializers import ExpenseRejectSerializer, ExpenseWriteSerializer
from expenses.services import BudgetService, DashboardService, ExpenseWorkflowService


@pytest.fixture
def roles(db):
    return {
        ROLE_MANAGER: Group.objects.get_or_create(name=ROLE_MANAGER)[0],
        ROLE_EMPLOYEE: Group.objects.get_or_create(name=ROLE_EMPLOYEE)[0],
    }


@pytest.fixture
def employee_user(roles):
    user = User.objects.create_user(username="emp_unit", password="password123")
    user.groups.add(roles[ROLE_EMPLOYEE])
    return user


@pytest.fixture
def other_employee_user(roles):
    user = User.objects.create_user(username="emp_other", password="password123")
    user.groups.add(roles[ROLE_EMPLOYEE])
    return user


@pytest.fixture
def manager_user(roles):
    user = User.objects.create_user(username="mgr_unit", password="password123")
    user.groups.add(roles[ROLE_MANAGER])
    return user


@pytest.mark.django_db
class TestSystemActors:
    def test_resolve_actor_returns_polymorphic_instances(
        self, employee_user, manager_user
    ):
        emp_actor = SystemUser.resolve_actor(employee_user)
        mgr_actor = SystemUser.resolve_actor(manager_user)

        assert isinstance(emp_actor, EmployeeUser)
        assert isinstance(mgr_actor, ManagerUser)

    def test_employee_actor_can_submit_update_and_delete_own_pending_expense(
        self, employee_user
    ):
        actor = SystemUser.resolve_actor(employee_user)
        assert isinstance(actor, EmployeeUser)
        expense = actor.submit_expense(
            title="Taxi",
            description="Airport transfer",
            amount=Decimal("85.50"),
            category="transport",
        )
        assert expense.status == Expense.Status.PENDING
        assert expense.requester_id == employee_user.id

        updated = actor.update_expense(expense, title="Uber", amount=Decimal("60.00"))
        assert updated.title == "Uber"
        assert updated.amount == Decimal("60.00")

        actor.delete_expense(updated)
        assert not Expense.objects.filter(pk=updated.pk).exists()

    def test_employee_actor_cannot_modify_other_employee_expense(
        self, employee_user, other_employee_user
    ):
        owner = SystemUser.resolve_actor(employee_user)
        intruder = SystemUser.resolve_actor(other_employee_user)
        assert isinstance(owner, EmployeeUser)
        assert isinstance(intruder, EmployeeUser)

        expense = owner.submit_expense(
            title="Hotel",
            description="1 night",
            amount=Decimal("400.00"),
            category="lodging",
        )

        with pytest.raises(BusinessRuleException) as exc:
            intruder.update_expense(expense, title="Hacked")
        assert exc.value.status_code == 403


@pytest.mark.django_db
class TestExpenseQuerySetAndBudget:
    def test_filter_by_ignores_empty_and_none_values(self, employee_user):
        Expense.objects.create(
            title="Lunch",
            description="Team lunch",
            amount=Decimal("120.00"),
            category="food",
            requester=employee_user,
        )
        qs = Expense.objects.filter_by(  # type: ignore[attr-defined]
            status="", category=None
        )
        assert qs.count() == 1

        filtered = Expense.objects.filter_by(  # type: ignore[attr-defined]
            status=Expense.Status.APPROVED, category=""
        )
        assert filtered.count() == 0

    def test_budget_service_considers_only_current_month_approved(self, employee_user):
        now = timezone.now()
        last_month = now.replace(day=1) - timedelta(days=10)

        old_approved = Expense.objects.create(
            title="Old Laptop",
            description="Last month",
            amount=Decimal("6000.00"),
            category="equipment",
            requester=employee_user,
            status=Expense.Status.APPROVED,
            approved_at=last_month,
        )
        Expense.objects.filter(pk=old_approved.pk).update(approved_at=last_month)

        Expense.objects.create(
            title="Current Monitor",
            description="This month",
            amount=Decimal("2500.00"),
            category="equipment",
            requester=employee_user,
            status=Expense.Status.APPROVED,
            approved_at=now,
        )

        assert BudgetService.get_available_balance(reference_dt=now) == Decimal(
            "7500.00"
        )


@pytest.mark.django_db
class TestWorkflowAndDashboardServices:
    def test_approve_enforces_budget_and_state_immutability(self, employee_user):
        over_budget = Expense.objects.create(
            title="Server",
            description="Expensive hardware",
            amount=Decimal("10000.01"),
            category="infra",
            requester=employee_user,
        )
        with pytest.raises(BudgetExceededError):
            ExpenseWorkflowService.approve(over_budget.id)

        valid = Expense.objects.create(
            title="Keyboard",
            description="Mechanical keyboard",
            amount=Decimal("500.00"),
            category="equipment",
            requester=employee_user,
        )
        approved = ExpenseWorkflowService.approve(valid.id)
        assert approved.status == Expense.Status.APPROVED
        assert approved.approved_at is not None

        with pytest.raises(ExpenseStateConflictError):
            ExpenseWorkflowService.approve(valid.id)

    def test_reject_requires_non_empty_reason(self, employee_user):
        expense = Expense.objects.create(
            title="Gift",
            description="Personal item",
            amount=Decimal("150.00"),
            category="other",
            requester=employee_user,
        )
        with pytest.raises(MissingRejectionReasonError):
            ExpenseWorkflowService.reject(expense.id, "   ")

        rejected = ExpenseWorkflowService.reject(expense.id, "Not eligible")
        assert rejected.status == Expense.Status.REJECTED
        assert rejected.rejection_reason == "Not eligible"

    def test_dashboard_metrics_calculation(self, employee_user):
        now = timezone.now()
        Expense.objects.create(
            title="Pending item",
            description="Desc",
            amount=Decimal("300.00"),
            category="food",
            requester=employee_user,
            status=Expense.Status.PENDING,
        )
        Expense.objects.create(
            title="Approved item",
            description="Desc",
            amount=Decimal("1200.00"),
            category="travel",
            requester=employee_user,
            status=Expense.Status.APPROVED,
            approved_at=now,
        )

        metrics = DashboardService.get_metrics(reference_dt=now).to_dict()
        assert metrics == {
            "total_requested": 2,
            "total_pending": "300.00",
            "total_approved_month": "1200.00",
            "total_rejected": "0.00",
            "available_balance": "8800.00",
        }


class TestSerializersAndPagination:
    def test_write_serializer_validates_positive_amount(self):
        serializer = ExpenseWriteSerializer(
            data={
                "title": "Invalid",
                "description": "Zero amount",
                "amount": "0.00",
                "category": "food",
            }
        )
        assert not serializer.is_valid()
        assert "amount" in serializer.errors

    def test_reject_serializer_accepts_blank_for_service_validation(self):
        serializer = ExpenseRejectSerializer(data={})
        assert serializer.is_valid()
        assert serializer.validated_data == {"rejection_reason": ""}

    def test_standard_meta_pagination_structure(self):
        factory = APIRequestFactory()
        request = factory.get("/api/expenses/?page=2&items_per_page=2")
        # Wrap with DRF Request
        from rest_framework.request import Request

        drf_request = Request(request)
        paginator = StandardMetaPagination()
        items = list(range(5))
        page = paginator.paginate_queryset(items, drf_request)
        response = paginator.get_paginated_response(page)

        assert response.data is not None
        assert response.data["meta"] == {
            "total_items": 5,
            "total_pages": 3,
            "items_per_page": 2,
            "page": 2,
        }
        assert response.data["results"] == [2, 3]
