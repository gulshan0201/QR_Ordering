from rest_framework import viewsets, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions import IsStaffUser
from .models import Notification
from .serializers import NotificationSerializer
class NotificationViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [IsStaffUser]
    filterset_fields = ["kind", "is_read"]
    @action(detail=True, methods=["post"])
    def read(self, request, pk=None):
        n = self.get_object(); n.is_read = True; n.save()
        return Response(NotificationSerializer(n).data)
