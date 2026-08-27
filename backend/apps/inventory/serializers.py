from rest_framework import serializers
from .models import InventoryItem
class InventoryItemSerializer(serializers.ModelSerializer):
    is_low_stock = serializers.BooleanField(read_only=True)
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    class Meta:
        model = InventoryItem
        fields = ["id", "name", "supplier", "supplier_name", "quantity", "unit",
                  "purchase_date", "expiry_date", "low_stock_threshold", "is_low_stock"]
