from rest_framework import viewsets, status
from rest_framework.response import Response
from apps.orders.models import Order
from .models import Payment
from .serializers import PaymentSerializer
class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.select_related("order").all()
    serializer_class = PaymentSerializer
    filterset_fields = ["method", "state", "order"]
    def perform_create(self, serializer):
        payment = serializer.save(state=Payment.State.SUCCESS)
        # atomically mark the order paid
        order = payment.order
        order.payment_status = Order.PaymentStatus.PAID
        order.save(update_fields=["payment_status"])
        from apps.notifications.models import Notification
        Notification.objects.create(kind=Notification.Kind.PAYMENT,
            message=f"Payment received for {order.order_number} via {payment.method}")
