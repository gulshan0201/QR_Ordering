from rest_framework import serializers
from .models import Reservation
class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = ["id", "customer", "guest_name", "guest_phone", "table",
                  "date", "time", "guests", "status", "created_at"]
        read_only_fields = ["status", "customer"]
