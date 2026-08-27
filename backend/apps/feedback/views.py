from rest_framework import viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import Feedback
from .serializers import FeedbackSerializer
class FeedbackViewSet(viewsets.ModelViewSet):
    queryset = Feedback.objects.all()
    serializer_class = FeedbackSerializer
    filterset_fields = ["menu_item", "rating"]
    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated()]
    def perform_create(self, serializer):
        fb = serializer.save(customer=self.request.user)
        from apps.notifications.models import Notification
        Notification.objects.create(kind=Notification.Kind.REVIEW,
            message=f"New {fb.rating}★ review received.")
