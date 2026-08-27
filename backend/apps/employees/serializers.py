from rest_framework import serializers
from .models import EmployeeProfile
class EmployeeProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)
    role = serializers.CharField(source="user.role", read_only=True)
    name = serializers.SerializerMethodField()
    class Meta:
        model = EmployeeProfile
        fields = ["id", "email", "name", "role", "position", "salary", "shift", "joining_date"]
    def get_name(self, o): return f"{o.user.first_name} {o.user.last_name}".strip()
