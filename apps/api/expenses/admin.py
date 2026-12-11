from django.contrib import admin

from expenses.models import Expense


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "amount",
        "category",
        "status",
        "requester",
        "created_at",
        "approved_at",
    )
    list_filter = ("status", "category", "created_at")
    search_fields = ("title", "description", "requester__username")
    readonly_fields = ("created_at", "updated_at", "approved_at")
