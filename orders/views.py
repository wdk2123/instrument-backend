# orders/views.py

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Order
from .serializers import OrderSerializer, CreateOrderSerializer


class OrderViewSet(viewsets.ModelViewSet):
    """
    GET    /api/orders/           - List user's orders
    POST   /api/orders/           - Create new order
    GET    /api/orders/{id}/      - Order detail
    GET    /api/orders/track/?order_number=ETM-XXXX  - Track order
    """
    serializer_class = OrderSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Order.objects.all()
        if user.is_authenticated:
            return Order.objects.filter(user=user)
        return Order.objects.none()

    def get_serializer_class(self):
        if self.action == 'create':
            return CreateOrderSerializer
        return OrderSerializer

    def get_permissions(self):
        if self.action in ['create', 'track_order']:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    @action(detail=False, methods=['get'],
            permission_classes=[permissions.AllowAny])
    def track_order(self, request):
        """Track order by order number"""
        order_number = request.query_params.get('order_number')
        if not order_number:
            return Response(
                {"error": "Please provide order_number"},
                status=status.HTTP_400_BAD_REQUEST
            )
        try:
            order = Order.objects.get(order_number=order_number)
            serializer = OrderSerializer(order)
            return Response(serializer.data)
        except Order.DoesNotExist:
            return Response(
                {"error": "Order not found"},
                status=status.HTTP_404_NOT_FOUND
            )