class ErrorMessages:
    """Centralized domain and permission error messages."""

    ONLY_MANAGERS = "Only managers can perform this action."
    ONLY_PENDING_MODIFIABLE = (
        "Only pending expenses can be modified or deleted by their owner."
    )
    ONLY_PENDING_APPROVABLE = "Only pending expenses can be approved."
    ONLY_PENDING_REJECTABLE = "Only pending expenses can be rejected."
    REJECTION_REASON_REQUIRED = "Rejection reason is required."
    INSUFFICIENT_BUDGET = "Insufficient monthly budget. Available: {available:.2f}."
    INVALID_AMOUNT = "Amount must be greater than zero."
