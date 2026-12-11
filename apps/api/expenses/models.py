from decimal import Decimal
from typing import ClassVar

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum
from django.db.models.functions import Coalesce
from django.utils import timezone


class TimestampedModel(models.Model):
    """Abstract base model providing creation and update audit timestamps."""

    id: int
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering: ClassVar[list[str]] = ["-created_at"]


class FilterableQuerySet(models.QuerySet):
    """Reusable QuerySet supporting dynamic property filtering and locking."""

    def filter_by(self, **filters):
        clean_filters = {k: v for k, v in filters.items() if v is not None and v != ""}
        return self.filter(**clean_filters)

    def locked(self):
        return self.select_for_update()


class ExpenseQuerySet(FilterableQuerySet):
    """Domain-specific query methods for Expense."""

    def for_user(self, user, is_admin_role: bool = False):
        if is_admin_role:
            return self
        return self.filter(requester=user)

    def approved_in_month(self, reference_dt=None):
        dt = reference_dt or timezone.now()
        return self.filter(
            status=Expense.Status.APPROVED,
            approved_at__year=dt.year,
            approved_at__month=dt.month,
        )

    def total_amount(self) -> Decimal:
        return self.aggregate(total=Coalesce(Sum("amount"), Decimal("0.00")))["total"]


class ExpenseManager(models.Manager.from_queryset(ExpenseQuerySet)):  # type: ignore[misc]
    """Custom manager exposing ExpenseQuerySet methods to static type checkers."""


class Expense(TimestampedModel):
    """Corporate expense submitted by an employee for manager approval."""

    MONTHLY_BUDGET: ClassVar[Decimal] = Decimal("10000.00")

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    requester_id: int

    title = models.CharField(max_length=255)
    description = models.TextField()
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    category = models.CharField(max_length=100)
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="expenses",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    rejection_reason = models.TextField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True, db_index=True)

    objects: ClassVar[ExpenseManager] = ExpenseManager()

    class Meta(TimestampedModel.Meta):
        verbose_name = "Expense"
        verbose_name_plural = "Expenses"

    def __str__(self) -> str:
        return f"{self.title} ({self.status})"

    def has_status(self, status_value: str) -> bool:
        return self.status == status_value
