"""Create the demo groups and users of the system.

Usage: ``python manage.py seed_users``

Creates the groups ``manager`` and ``employee`` and the users:

- ``manager1`` (group manager)
- ``employee1`` and ``employee2`` (group employee)

All with the password ``password123``. The command is idempotent: it can be
run several times without duplicating records.
"""

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.roles import ROLE_EMPLOYEE, ROLE_MANAGER

DEFAULT_PASSWORD = "password123"

USERS = [
    ("manager1", ROLE_MANAGER),
    ("employee1", ROLE_EMPLOYEE),
    ("employee2", ROLE_EMPLOYEE),
]


class Command(BaseCommand):
    help = "Create groups (manager, employee) and demo users."

    @transaction.atomic
    def handle(self, *args, **options):
        groups = {}
        for name in (ROLE_MANAGER, ROLE_EMPLOYEE):
            groups[name], _ = Group.objects.get_or_create(name=name)
            self.stdout.write(f"Group ensured: {name}")

        for username, role in USERS:
            user, created = User.objects.get_or_create(username=username)
            user.set_password(DEFAULT_PASSWORD)
            user.save()
            user.groups.set([groups[role]])
            action = "created" if created else "updated"
            self.stdout.write(f"User {action}: {username} (role: {role})")

        self.stdout.write(self.style.SUCCESS(f"Default password for all users: {DEFAULT_PASSWORD}"))
