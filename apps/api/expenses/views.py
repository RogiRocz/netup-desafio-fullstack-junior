from typing import Any, ClassVar, cast

from accounts.models import ManagerUser, SystemUser
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from expenses.models import Expense
from expenses.pagination import StandardMetaPagination
from expenses.permissions import IsManager, IsOwnerAndPendingForWrite, IsOwnerOrManager
from expenses.serializers import (
    ExpenseReadSerializer,
    ExpenseRejectSerializer,
    ExpenseWriteSerializer,
)


class BaseDomainViewSet(viewsets.ModelViewSet):
    """Reusable base ViewSet with standard pagination, dynamic filtering, and action serializer mapping."""

    pagination_class = StandardMetaPagination
    filterable_fields: ClassVar[tuple[str, ...]] = ()
    serializer_action_classes: ClassVar[dict[str, type]] = {}

    def get_serializer_class(self):
        return self.serializer_action_classes.get(
            self.action, super().get_serializer_class()
        )

    def apply_query_filters(self, queryset):
        if not self.filterable_fields or not hasattr(queryset, "filter_by"):
            return queryset
        filters = {
            field: self.request.GET.get(field) for field in self.filterable_fields
        }
        return queryset.filter_by(**filters)


class ExpenseViewSet(BaseDomainViewSet):
    """CRUD and workflow transitions for corporate expenses."""

    queryset = Expense.objects.select_related("requester").all()
    serializer_class = ExpenseReadSerializer
    serializer_action_classes: ClassVar[dict[str, type]] = {
        "create": ExpenseWriteSerializer,
        "update": ExpenseWriteSerializer,
        "partial_update": ExpenseWriteSerializer,
        "reject": ExpenseRejectSerializer,
    }
    filterable_fields: ClassVar[tuple[str, ...]] = ("status", "category")
    permission_classes: ClassVar[list[type[permissions.BasePermission]]] = [
        permissions.IsAuthenticated,
        IsOwnerOrManager,
        IsOwnerAndPendingForWrite,
    ]

    def get_actor(self) -> SystemUser:
        return SystemUser.resolve_actor(cast(Any, self.request.user))

    def get_queryset(self):
        actor = self.get_actor()
        base_qs = actor.accessible_expenses().select_related("requester")
        return self.apply_query_filters(base_qs)

    def perform_create(self, serializer):
        serializer.save(requester=self.request.user)

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[permissions.IsAuthenticated, IsManager],
    )
    def approve(self, request, pk=None):
        self.get_object()
        manager: ManagerUser = self.get_actor()
        expense = manager.approve_expense(expense_id=int(pk))
        return Response(ExpenseReadSerializer(expense).data, status=status.HTTP_200_OK)

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[permissions.IsAuthenticated, IsManager],
    )
    def reject(self, request, pk=None):
        self.get_object()
        input_serializer = self.get_serializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        manager: ManagerUser = self.get_actor()
        expense = manager.reject_expense(
            expense_id=int(pk),
            reason=input_serializer.validated_data.get("rejection_reason", ""),
        )
        return Response(ExpenseReadSerializer(expense).data, status=status.HTTP_200_OK)


class DashboardView(APIView):
    """Manager dashboard summary endpoint."""

    permission_classes: ClassVar[list[type[permissions.BasePermission]]] = [
        permissions.IsAuthenticated,
        IsManager,
    ]

    def get(self, request):
        manager = cast(ManagerUser, SystemUser.resolve_actor(request.user))
        metrics = manager.get_dashboard_metrics()
        return Response(metrics.to_dict(), status=status.HTTP_200_OK)
