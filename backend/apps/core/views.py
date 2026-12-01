"""Endpoint de salud del sistema."""
from django.db import connection
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.core.exceptions import build_error
from apps.core.schema import data_envelope


@extend_schema(
    responses={
        200: data_envelope(
            "HealthResponse",
            inline_serializer(
                name="HealthData",
                fields={
                    "status": serializers.CharField(),
                    "db": serializers.ChoiceField(choices=["ok", "error"]),
                },
            ),
        )
    }
)
@api_view(["GET"])
@permission_classes([AllowAny])
def health_view(_request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        db = "ok"
    except Exception:  # noqa: BLE001 - el healthcheck debe degradar, no derribar
        db = "error"
        return build_error("BD_NO_DISPONIBLE", "La base de datos no responde.", 503)

    return Response({"data": {"status": "ok", "db": db}})
