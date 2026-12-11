from typing import TYPE_CHECKING, ClassVar

from django.contrib.auth.models import User, UserManager
from expenses.constants import ErrorMessages
from expenses.exceptions import BusinessRuleException, ExpenseStateConflictError
from expenses.models import Expense
from expenses.services import DashboardMetrics, DashboardService, ExpenseWorkflowService

from accounts.roles import ROLE_EMPLOYEE, ROLE_MANAGER, get_role

if TYPE_CHECKING:
    from django.db.models import QuerySet


class RoleUserManager(UserManager):
    """Filters users belonging to a specific Django group role."""

    role_name: ClassVar[str | None] = None

    def get_queryset(self):
        qs = super().get_queryset()
        if self.role_name:
            return qs.filter(groups__name=self.role_name)
        return qs


class SystemUser(User):
    """Base domain proxy for authenticated system actors."""

    id: int

    class Meta:
        proxy = True

    @property
    def role(self) -> str | None:
        return get_role(self)

    @classmethod
    def resolve_actor(cls, user: User) -> "EmployeeUser | ManagerUser | SystemUser":
        """Polymorphic factory returning the specialized actor instance for the user's role."""
        role = get_role(user)
        actor_map: dict[str, type[SystemUser]] = {
            ROLE_MANAGER: ManagerUser,
            ROLE_EMPLOYEE: EmployeeUser,
        }
        actor_cls = actor_map.get(role, cls) if role is not None else cls
        actor = actor_cls(
            id=user.pk,
            username=user.username,
            email=user.email,
            is_active=user.is_active,
            is_staff=user.is_staff,
            is_superuser=user.is_superuser,
        )
        actor._state = user._state
        return actor

    def accessible_expenses(self) -> "QuerySet[Expense]":
        return Expense.objects.none()

    def submit_expense(self, **data) -> Expense:
        return Expense.objects.create(requester=self, **data)


class EmployeeManager(RoleUserManager):
    role_name: ClassVar[str | None] = ROLE_EMPLOYEE


class EmployeeUser(SystemUser):
    """Actor representing an Employee and their allowed domain actions."""

    objects: ClassVar[EmployeeManager] = EmployeeManager()

    class Meta:
        proxy = True
        verbose_name = "Employee"
        verbose_name_plural = "Employees"

    def accessible_expenses(self) -> "QuerySet[Expense]":
        return Expense.objects.filter(requester_id=self.id)

    def _ensure_can_modify(self, expense: Expense) -> None:
        if expense.requester_id != self.id:
            raise BusinessRuleException(
                detail=ErrorMessages.ONLY_PENDING_MODIFIABLE, status_code=403
            )
        if not expense.has_status(Expense.Status.PENDING):
            raise ExpenseStateConflictError(
                detail=ErrorMessages.ONLY_PENDING_MODIFIABLE
            )

    def update_expense(self, expense: Expense, **data) -> Expense:
        self._ensure_can_modify(expense)
        for field, value in data.items():
            setattr(expense, field, value)
        expense.save()
        return expense

    def delete_expense(self, expense: Expense) -> None:
        self._ensure_can_modify(expense)
        expense.delete()


class ManagerManager(RoleUserManager):
    role_name: ClassVar[str | None] = ROLE_MANAGER


class ManagerUser(SystemUser):
    """Actor representing a Manager and their approval/governance actions."""

    objects: ClassVar[ManagerManager] = ManagerManager()

    class Meta:
        proxy = True
        verbose_name = "Manager"
        verbose_name_plural = "Managers"

    def accessible_expenses(self) -> "QuerySet[Expense]":
        return Expense.objects.all()

    def approve_expense(self, expense_id: int) -> Expense:
        return ExpenseWorkflowService.approve(expense_id=expense_id)

    def reject_expense(self, expense_id: int, reason: str) -> Expense:
        return ExpenseWorkflowService.reject(expense_id=expense_id, reason=reason)

    def get_dashboard_metrics(self) -> DashboardMetrics:
        return DashboardService.get_metrics()
