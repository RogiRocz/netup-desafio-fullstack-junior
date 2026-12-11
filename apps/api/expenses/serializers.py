from decimal import Decimal

from rest_framework import serializers

from expenses.constants import ErrorMessages
from expenses.models import Expense


class ExpenseReadSerializer(serializers.ModelSerializer):
    """Serializer for reading expense details and list items."""

    class Meta:
        model = Expense
        fields = (
            "id",
            "title",
            "description",
            "amount",
            "category",
            "requester",
            "created_at",
            "updated_at",
            "status",
            "rejection_reason",
            "approved_at",
        )
        read_only_fields = fields


class ExpenseWriteSerializer(serializers.ModelSerializer):
    """Serializer for creating and updating expenses (enforces BR01, BR02, BR09)."""

    class Meta:
        model = Expense
        fields = (
            "id",
            "title",
            "description",
            "amount",
            "category",
            "requester",
            "created_at",
            "status",
            "rejection_reason",
            "approved_at",
        )
        read_only_fields = (
            "id",
            "requester",
            "created_at",
            "status",
            "rejection_reason",
            "approved_at",
        )

    def validate_amount(self, value: Decimal) -> Decimal:
        if value is None or value <= Decimal("0.00"):
            raise serializers.ValidationError(ErrorMessages.INVALID_AMOUNT)
        return value


class ExpenseRejectSerializer(serializers.Serializer):
    """Input serializer for rejecting an expense (BR05)."""

    rejection_reason = serializers.CharField(
        allow_blank=True, required=False, default=""
    )
