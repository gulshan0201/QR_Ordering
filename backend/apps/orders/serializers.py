from rest_framework import serializers
from .models import Order, OrderItem

class OrderItemSerializer(serializers.ModelSerializer):
    line_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    class Meta:
        model = OrderItem
        fields = ["id", "menu_item", "name", "unit_price", "quantity", "line_total"]

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    customer_email = serializers.EmailField(source="customer.email", read_only=True)
    table_number = serializers.IntegerField(source="table.number", read_only=True, default=None)
    class Meta:
        model = Order
        fields = ["id", "order_number", "customer", "customer_email", "table",
                  "table_number", "order_type", "status", "subtotal", "discount",
                  "tax", "total", "payment_status", "coupon", "items", "created_at"]
        read_only_fields = fields

class CheckoutSerializer(serializers.Serializer):
    order_type = serializers.ChoiceField(choices=Order.OrderType.choices,
                                         default=Order.OrderType.DINE_IN)
    table = serializers.IntegerField(required=False, allow_null=True)
    coupon = serializers.CharField(required=False, allow_blank=True, default="")
