"""JWT authentication tests (endpoints already implemented).

These tests must pass from the start: they validate the environment and the
authentication contract the candidate will use in the frontend.
"""

import pytest

from acceptance_helpers import DEFAULT_PASSWORD

pytestmark = pytest.mark.auth


def test_login_returns_access_and_refresh(manager, anonymous_client):
    """Contract: POST /api/auth/login/ with username and password returns access and refresh."""
    response = anonymous_client.post(
        "/api/auth/login/",
        {"username": manager.username, "password": DEFAULT_PASSWORD},
        format="json",
    )
    assert response.status_code == 200
    assert "access" in response.data
    assert "refresh" in response.data


def test_login_with_invalid_password_returns_401(manager, anonymous_client):
    """Contract: invalid credentials do not authenticate."""
    response = anonymous_client.post(
        "/api/auth/login/",
        {"username": manager.username, "password": "wrong-password"},
        format="json",
    )
    assert response.status_code == 401


def test_me_returns_id_username_and_role(employee1, jwt_client):
    """Contract: GET /api/auth/me/ returns id, username and role of the logged-in user."""
    client = jwt_client(employee1.username)
    response = client.get("/api/auth/me/")
    assert response.status_code == 200
    assert response.data["id"] == employee1.id
    assert response.data["username"] == employee1.username
    assert response.data["role"] == "employee"


def test_me_without_token_returns_401(anonymous_client):
    """Contract: protected routes require an Authorization Bearer header."""
    response = anonymous_client.get("/api/auth/me/")
    assert response.status_code == 401
