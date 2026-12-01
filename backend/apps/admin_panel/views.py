"""Métricas del panel administrativo."""
from django.db.models import F, Count, Sum
from django.utils import timezone
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalogo.models import Producto
from apps.core.permissions import require_roles
from apps.core.schema import data_envelope
from apps.pedidos.models import Pedido


class DashboardView(APIView):
    permission_classes = [
        IsAuthenticated,
        require_roles(
            "admin_general", "operador_inventario", "operador_logistica", "operador_ventas"
        ),
    ]

    @extend_schema(
        responses={
            200: data_envelope(
                "DashboardResponse",
                inline_serializer(
                    name="DashboardData",
                    fields={
                        "ventas_mes": serializers.IntegerField(),
                        "ingresos_mes": serializers.CharField(),
                        "pedidos_pendientes": serializers.IntegerField(),
                        "stock_bajo": serializers.IntegerField(),
                        "total_productos": serializers.IntegerField(),
                        "pedidos_por_estado": serializers.ListField(
                            child=inline_serializer(
                                name="PedidosPorEstado",
                                fields={
                                    "estado": serializers.CharField(),
                                    "total": serializers.IntegerField(),
                                },
                            )
                        ),
                    },
                ),
            )
        }
    )
    def get(self, _request):
        inicio_mes = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        del_mes = Pedido.objects.filter(
            created_at__gte=inicio_mes
        ).exclude(estado=Pedido.Estado.CANCELADO)
        ingresos = del_mes.aggregate(total=Sum("total"))["total"] or 0
        return Response(
            {
                "data": {
                    "ventas_mes": del_mes.count(),
                    "ingresos_mes": str(ingresos),
                    "pedidos_pendientes": Pedido.objects.filter(
                        estado=Pedido.Estado.PENDIENTE
                    ).count(),
                    "stock_bajo": Producto.objects.filter(
                        activo=True, stock__lte=F("stock_minimo")
                    ).count(),
                    "total_productos": Producto.objects.filter(activo=True).count(),
                    "pedidos_por_estado": list(
                        Pedido.objects.values("estado").annotate(total=Count("id"))
                    ),
                }
            }
        )
