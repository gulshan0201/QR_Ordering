from rest_framework import viewsets
from apps.accounts.permissions import IsAdminOrManager
from .models import Supplier
from .serializers import SupplierSerializer
class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [IsAdminOrManager]
    search_fields = ["name", "contact_person"]
