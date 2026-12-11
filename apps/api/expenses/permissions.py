from accounts.roles import is_manager
from rest_framework import permissions

from expenses.constants import ErrorMessages
from expenses.models import Expense


class IsManager(permissions.BasePermission):
    """Allows access only to users with the manager role (BR03, Dashboard)."""

    message = ErrorMessages.ONLY_MANAGERS

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user and request.user.is_authenticated and is_manager(request.user)
        )


class IsOwnerOrManager(permissions.BasePermission):
    """Allows managers to read all expenses, and employees to access only their own (BR06)."""

    def has_object_permission(self, request, view, obj) -> bool:
        if is_manager(request.user):
            return True
        return obj.requester_id == request.user.id


class IsOwnerAndPendingForWrite(permissions.BasePermission):
    """Restricts edit/delete operations to the expense owner while status is pending (BR04)."""

    message = ErrorMessages.ONLY_PENDING_MODIFIABLE

    def has_object_permission(self, request, view, obj) -> bool:
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.requester_id == request.user.id and obj.has_status(
            Expense.Status.PENDING
        )
