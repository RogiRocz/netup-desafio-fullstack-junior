"""Shared fixtures of the acceptance tests.

Assumptions (also documented in CONTRACT.md):

- The user's role is the Django group ``manager`` or ``employee``.
- The tests call the API only by URL (``rest_framework.test.APIClient``),
  without importing the candidate's models. The only exception is access to the
  ``expenses.Expense`` model via ``apps.get_model``, used to simulate approval
  dates from previous months (see ``acceptance_helpers.expense_model``).
- Each test runs in an isolated test database (pytest-django's ``db`` fixture).
"""

import os
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
API_DIR = REPO_ROOT / "apps" / "api"
ACCEPTANCE_DIR = Path(__file__).resolve().parent

for path in (str(API_DIR), str(ACCEPTANCE_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

from rest_framework.test import APIClient  # noqa: E402

from acceptance_helpers import DEFAULT_PASSWORD  # noqa: E402


@pytest.fixture(autouse=True)
def _test_database(db):
    """Every acceptance test uses the pytest-django test database."""


@pytest.fixture(autouse=True, scope="session")
def _fast_hasher():
    """Use a fast password hasher in the tests to speed up user creation.

    Does not change any business rule: only the hashing algorithm used in the test database.
    """
    from django.test import override_settings

    with override_settings(
        PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"]
    ):
        yield


@pytest.fixture
def groups(db):
    """Create the ``manager`` and ``employee`` groups and return them by name."""
    from django.contrib.auth.models import Group

    return {
        name: Group.objects.get_or_create(name=name)[0]
        for name in ("manager", "employee")
    }


def _create_user(username, role, groups):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username=username, password=DEFAULT_PASSWORD)
    user.groups.add(groups[role])
    return user


@pytest.fixture
def manager(groups):
    """User with the manager role."""
    return _create_user("manager_test", "manager", groups)


@pytest.fixture
def employee1(groups):
    """Employee user (first)."""
    return _create_user("employee_one", "employee", groups)


@pytest.fixture
def employee2(groups):
    """Employee user (second, to test isolation between employees)."""
    return _create_user("employee_two", "employee", groups)


@pytest.fixture
def anonymous_client():
    """HTTP client without authentication."""
    return APIClient()


@pytest.fixture
def client_for():
    """Factory of clients authenticated via ``force_authenticate`` for a user."""

    def _factory(user):
        client = APIClient()
        client.force_authenticate(user=user)
        return client

    return _factory


@pytest.fixture
def jwt_client():
    """Factory of clients that obtain the token from the login endpoint (real JWT)."""

    def _factory(username, password=DEFAULT_PASSWORD):
        client = APIClient()
        response = client.post(
            "/api/auth/login/",
            {"username": username, "password": password},
            format="json",
        )
        assert response.status_code == 200, response.content
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        return client

    return _factory
