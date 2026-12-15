"""Authentication endpoints (already implemented).

- ``POST /api/auth/login/``: receives ``username`` and ``password`` and returns
  ``access`` and ``refresh`` (JWT via djangorestframework-simplejwt).
- ``GET /api/auth/me/``: returns ``id``, ``username`` and ``role`` of the logged-in user.
"""

from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from accounts.roles import get_role


class LoginView(TokenObtainPairView):
    """Username and password authentication, returning a JWT token pair."""

    permission_classes = (AllowAny,)


class MeView(APIView):
    """Data of the authenticated user and their role in the system."""

    def get(self, request):
        user = request.user
        return Response(
            {
                "id": user.id,
                "username": user.username,
                "role": get_role(user),
            }
        )
