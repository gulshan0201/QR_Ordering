from rest_framework import serializers
from .models import MenuItem
class MenuItemSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    effective_price = serializers.DecimalField(max_digits=8, decimal_places=2, read_only=True)
    class Meta:
        model = MenuItem
        fields = ["id", "category", "category_name", "name", "description", "price",
                  "offer_price", "effective_price", "prep_time", "ingredients",
                  "calories", "is_veg", "is_available", "rating", "image", "image_url", "created_at"]
