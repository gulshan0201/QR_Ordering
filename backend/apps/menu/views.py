from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from apps.accounts.permissions import IsAdminOrManager
from .models import MenuItem
from .serializers import MenuItemSerializer
class MenuItemViewSet(viewsets.ModelViewSet):
    queryset = MenuItem.objects.select_related("category").all()
    serializer_class = MenuItemSerializer
    filterset_fields = ["category", "is_veg", "is_available"]
    search_fields = ["name", "description"]
    ordering_fields = ["price", "rating", "name"]
    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAdminOrManager()]
