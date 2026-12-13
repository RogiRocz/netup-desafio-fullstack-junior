"""User roles of the system.

A user's role is defined by the Django group the user belongs to:
``manager`` or ``employee``. This module is ready to use and can be reused in
the permissions of the ``expenses`` app.
"""

from django.contrib.auth.models import AbstractBaseUser, AnonymousUser, PermissionsMixin

ROLE_MANAGER = "manager"
ROLE_EMPLOYEE = "employee"

UserType = AbstractBaseUser | AnonymousUser


def get_role(user: UserType | None) -> str | None:
    """Return ``manager``, ``employee`` or ``None`` for users without a role."""
    if not user or not user.is_authenticated or not isinstance(user, PermissionsMixin):
        return None
    group_names = set(user.groups.values_list("name", flat=True))
    if ROLE_MANAGER in group_names:
        return ROLE_MANAGER
    if ROLE_EMPLOYEE in group_names:
        return ROLE_EMPLOYEE
    return None


def is_manager(user: UserType | None) -> bool:
    """Indicate whether the user has the manager role."""
    return get_role(user) == ROLE_MANAGER
