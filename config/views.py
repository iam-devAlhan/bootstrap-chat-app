from django.http.response import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db import connections
from django.db.utils import OperationalError

@require_http_methods(["GET"])
def liveness_check_view(request):
    """
    Confirms that the Django application process is responding.
    Does not depend on database availability.
    """
    return JsonResponse(
        {"status": "alive"},
        status=200
    )

@require_http_methods(["GET"])
def health_check_view(request):
    try:
        connections["default"].cursor().execute("SELECT 1")
        return JsonResponse({"status": "healthy", "database": "ok"}, status=200)
    except OperationalError:
        return JsonResponse({"status": "unhealthy", "database": "unreachable"}, status=503)