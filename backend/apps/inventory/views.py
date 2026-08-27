from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions import IsStaffUser, IsAdminOrManager
from .models import InventoryItem
from .serializers import InventoryItemSerializer
class InventoryViewSet(viewsets.ModelViewSet):
    queryset = InventoryItem.objects.select_related("supplier").all()
    serializer_class = InventoryItemSerializer
    search_fields = ["name"]
    def get_permissions(self):
        if self.action in ("list", "retrieve", "low_stock"):
            return [IsStaffUser()]
        return [IsAdminOrManager()]
    @action(detail=False, methods=["get"])
    def low_stock(self, request):
        items = [i for i in self.get_queryset() if i.is_low_stock]
        return Response(InventoryItemSerializer(items, many=True).data)
