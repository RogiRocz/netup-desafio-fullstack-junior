from typing import ClassVar

from rest_framework import status
from rest_framework.exceptions import APIException

from expenses.constants import ErrorMessages


class BusinessRuleException(APIException):
    """Base exception for all domain/business rule violations."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_detail: str | dict[str, str] = "A business rule was violated."
    default_code = "business_rule_violation"

    def __init__(self, detail=None, code=None, status_code=None):
        if status_code is not None:
            self.status_code = status_code
        super().__init__(
            detail=detail or self.default_detail, code=code or self.default_code
        )


class ExpenseStateConflictError(BusinessRuleException):
    """Raised when attempting an action incompatible with the current expense status (BR04)."""

    status_code = status.HTTP_409_CONFLICT
    default_detail = ErrorMessages.ONLY_PENDING_MODIFIABLE
    default_code = "expense_state_conflict"


class BudgetExceededError(BusinessRuleException):
    """Raised when approving an expense exceeds the available monthly budget (BR07)."""

    status_code = status.HTTP_409_CONFLICT
    default_detail = "Insufficient monthly budget."
    default_code = "budget_exceeded"

    def __init__(self, available_balance):
        detail = ErrorMessages.INSUFFICIENT_BUDGET.format(available=available_balance)
        super().__init__(detail=detail)


class MissingRejectionReasonError(BusinessRuleException):
    """Raised when rejecting an expense without a valid reason (BR05)."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_detail: ClassVar[dict[str, str]] = { # type: ignore[misc]
        "rejection_reason": ErrorMessages.REJECTION_REASON_REQUIRED
    }
    default_code = "missing_rejection_reason"
