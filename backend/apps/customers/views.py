from rest_framework import viewsets, mixins
from apps.accounts.permissions import IsStaffUser
from .models import CustomerProfile
from .serializers import CustomerProfileSerializer
class CustomerViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = CustomerProfile.objects.select_related("user").all()
    serializer_class = CustomerProfileSerializer
    permission_classes = [IsStaffUser]
    search_fields = ["user__email", "user__first_name", "user__last_name"]
