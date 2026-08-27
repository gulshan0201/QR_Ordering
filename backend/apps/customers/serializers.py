from rest_framework import serializers
from .models import CustomerProfile
class CustomerProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)
    name = serializers.SerializerMethodField()
    class Meta:
        model = CustomerProfile
        fields = ["id", "email", "name", "loyalty_points", "join_date"]
    def get_name(self, o): return f"{o.user.first_name} {o.user.last_name}".strip()
