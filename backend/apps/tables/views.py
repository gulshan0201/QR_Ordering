from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from apps.accounts.permissions import IsStaffUser
from .models import Table, DiningSession
from .serializers import TableSerializer


class TableViewSet(viewsets.ModelViewSet):
    queryset = Table.objects.all()
    serializer_class = TableSerializer
    filterset_fields = ["status"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        if self.action in ("my_session", "leave"):
            return [IsAuthenticated()]
        return [IsStaffUser()]

    @action(detail=False, methods=["get"], url_path="my-session")
    def my_session(self, request):
        """Current active dining session (table) for the logged-in customer."""
        s = DiningSession.objects.filter(customer=request.user, is_active=True).select_related("table").first()
        if not s:
            return Response({"active": False})
        return Response({"active": True, "table": s.table.number,
                         "started_at": s.started_at})

    @action(detail=False, methods=["post"])
    def leave(self, request):
        """End the customer's active session and free the table."""
        s = DiningSession.objects.filter(customer=request.user, is_active=True).select_related("table").first()
        if s:
            s.is_active = False
            s.ended_at = timezone.now()
            s.save(update_fields=["is_active", "ended_at"])
            s.table.status = Table.Status.AVAILABLE
            s.table.save(update_fields=["status"])
        return Response({"active": False})
