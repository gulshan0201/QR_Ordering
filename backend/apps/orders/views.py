from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from apps.accounts.models import User
from apps.accounts.permissions import IsStaffUser
from apps.cart.services import get_or_create_cart
from apps.tables.models import Table
from .models import Order
from .serializers import OrderSerializer, CheckoutSerializer
from .services import checkout, transition

class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    filterset_fields = ["status", "order_type", "payment_status"]

    def get_queryset(self):
        """Role-scoped querysets."""
        u = self.request.user
        qs = Order.objects.prefetch_related("items").all()
        if not u.is_authenticated:
            return qs.none()
        if u.role == User.Role.CUSTOMER:
            return qs.filter(customer=u)
        if u.role == User.Role.CHEF:
            # kitchen pipeline only
            return qs.filter(status__in=[Order.Status.ACCEPTED, Order.Status.PREPARING, Order.Status.READY])
        # Admin / Manager / Waiter / Cashier see all
        return qs

    @action(detail=False, methods=["post"], permission_classes=[AllowAny])
    def checkout(self, request):
        cart = get_or_create_cart(request)
        if cart is None:
            return Response({"detail": "No cart."}, status=400)
        s = CheckoutSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        table = None
        if s.validated_data.get("table"):
            table = Table.objects.filter(number=s.validated_data["table"]).first()
        elif request.user.is_authenticated:
            # fall back to the customer's active dining session table
            from apps.tables.models import DiningSession
            sess = DiningSession.objects.filter(customer=request.user, is_active=True).select_related("table").first()
            if sess:
                table = sess.table
        try:
            order = checkout(cart, request.user, s.validated_data["order_type"],
                             table, s.validated_data.get("coupon", ""))
        except ValueError as e:
            return Response({"detail": str(e)}, status=400)
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], permission_classes=[IsStaffUser])
    def transition(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get("status")
        try:
            transition(order, new_status)
        except ValueError as e:
            return Response({"detail": str(e)}, status=400)
        return Response(OrderSerializer(order).data)
