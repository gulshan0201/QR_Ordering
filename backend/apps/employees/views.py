from rest_framework import viewsets
from apps.accounts.permissions import IsAdminOrManager
from .models import EmployeeProfile
from .serializers import EmployeeProfileSerializer
class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = EmployeeProfile.objects.select_related("user").all()
    serializer_class = EmployeeProfileSerializer
    permission_classes = [IsAdminOrManager]
    search_fields = ["user__email", "position"]
    filterset_fields = ["shift"]
