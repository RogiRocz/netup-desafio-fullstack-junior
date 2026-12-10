"""Main API routing.

Authentication endpoints (``/api/auth/``) are already implemented.
The expense and dashboard endpoints must be implemented by the candidate in
the ``expenses`` app (file ``expenses/urls.py``), which is included under ``/api/``.
"""

from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from accounts.views import LoginView, MeView


def health(_request):
    """Simple health endpoint, used by the Docker Compose healthcheck."""
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health, name="health"),
    path("api/auth/login/", LoginView.as_view(), name="auth-login"),
    path("api/auth/me/", MeView.as_view(), name="auth-me"),
    path("api/", include("expenses.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
]
