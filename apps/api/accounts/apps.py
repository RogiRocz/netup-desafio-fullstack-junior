from django.apps import AppConfig


class AccountsConfig(AppConfig):
    """Configuration for the accounts and authentication app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "accounts"
    verbose_name = "Accounts"
