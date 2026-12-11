from dataclasses import dataclass
from decimal import Decimal

from django.db import transaction
from django.db.models import Count, Q, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone

from expenses.constants import ErrorMessages
from expenses.exceptions import (
    BudgetExceededError,
    ExpenseStateConflictError,
    MissingRejectionReasonError,
)
from expenses.models import Expense


class BudgetService:
    """Encapsulates monthly budget calculations using Expense.MONTHLY_BUDGET (BR07, BR08)."""

    @staticmethod
    def get_available_balance(reference_dt=None, lock: bool = False) -> Decimal:
        queryset = Expense.objects.approved_in_month(reference_dt)
        if lock:
            queryset = queryset.locked()
        approved_month = queryset.total_amount()
        return Expense.MONTHLY_BUDGET - approved_month


class ExpenseWorkflowService:
    """Handles state transitions for expenses with atomic locking (BR04, BR05, BR07, BR08)."""

    @staticmethod
    def _get_pending_expense_for_update(expense_id: int, error_message: str) -> Expense:
        expense = Expense.objects.locked().get(pk=expense_id)
        if not expense.has_status(Expense.Status.PENDING):
            raise ExpenseStateConflictError(detail=error_message)
        return expense

    @classmethod
    @transaction.atomic
    def approve(cls, expense_id: int) -> Expense:
        expense = cls._get_pending_expense_for_update(
            expense_id, ErrorMessages.ONLY_PENDING_APPROVABLE
        )

        now = timezone.now()
        available_balance = BudgetService.get_available_balance(
            reference_dt=now, lock=True
        )

        if expense.amount > available_balance:
            raise BudgetExceededError(available_balance)

        expense.status = Expense.Status.APPROVED
        expense.approved_at = now
        expense.rejection_reason = None
        expense.save(
            update_fields=["status", "approved_at", "rejection_reason", "updated_at"]
        )
        return expense

    @classmethod
    @transaction.atomic
    def reject(cls, expense_id: int, reason: str) -> Expense:
        cleaned_reason = (reason or "").strip()
        if not cleaned_reason:
            raise MissingRejectionReasonError()

        expense = cls._get_pending_expense_for_update(
            expense_id, ErrorMessages.ONLY_PENDING_REJECTABLE
        )

        expense.status = Expense.Status.REJECTED
        expense.rejection_reason = cleaned_reason
        expense.approved_at = None
        expense.save(
            update_fields=["status", "rejection_reason", "approved_at", "updated_at"]
        )
        return expense


@dataclass(frozen=True)
class DashboardMetrics:
    total_requested: int
    total_pending: Decimal
    total_approved_month: Decimal
    total_rejected: Decimal
    available_balance: Decimal

    def to_dict(self) -> dict:
        return {
            "total_requested": self.total_requested,
            "total_pending": f"{self.total_pending:.2f}",
            "total_approved_month": f"{self.total_approved_month:.2f}",
            "total_rejected": f"{self.total_rejected:.2f}",
            "available_balance": f"{self.available_balance:.2f}",
        }


class DashboardService:
    """Computes aggregated financial indicators for the manager dashboard."""

    @staticmethod
    def get_metrics(reference_dt=None) -> DashboardMetrics:
        now = reference_dt or timezone.now()
        zero = Decimal("0.00")

        aggregates = Expense.objects.aggregate(
            total_requested=Count("id"),
            total_pending=Coalesce(
                Sum("amount", filter=Q(status=Expense.Status.PENDING)),
                zero,
            ),
            total_approved_month=Coalesce(
                Sum(
                    "amount",
                    filter=Q(
                        status=Expense.Status.APPROVED,
                        approved_at__year=now.year,
                        approved_at__month=now.month,
                    ),
                ),
                zero,
            ),
            total_rejected=Coalesce(
                Sum("amount", filter=Q(status=Expense.Status.REJECTED)),
                zero,
            ),
        )

        approved_month = aggregates["total_approved_month"]
        available_balance = Expense.MONTHLY_BUDGET - approved_month

        return DashboardMetrics(
            total_requested=aggregates["total_requested"],
            total_pending=aggregates["total_pending"],
            total_approved_month=approved_month,
            total_rejected=aggregates["total_rejected"],
            available_balance=available_balance,
        )
