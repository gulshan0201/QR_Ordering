from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from apps.accounts.models import User
from apps.accounts.permissions import IsStaffUser
from .models import Reservation
from .serializers import ReservationSerializer
class ReservationViewSet(viewsets.ModelViewSet):
    serializer_class = ReservationSerializer
    filterset_fields = ["status", "date"]
    def get_permissions(self):
        if self.action == "create":
            return [AllowAny()]
        if self.action in ("approve", "reject", "list"):
            return [IsStaffUser()]
        return [IsStaffUser()]
    def get_queryset(self):
        u = self.request.user
        qs = Reservation.objects.all()
        if u.is_authenticated and u.role == User.Role.CUSTOMER:
            return qs.filter(customer=u)
        return qs
    def perform_create(self, serializer):
        u = self.request.user
        serializer.save(customer=u if u.is_authenticated else None)
    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        r = self.get_object(); r.status = Reservation.Status.APPROVED; r.save()
        return Response(ReservationSerializer(r).data)
    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        r = self.get_object(); r.status = Reservation.Status.REJECTED; r.save()
        return Response(ReservationSerializer(r).data)
