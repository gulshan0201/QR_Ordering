from django.db import models
class Notification(models.Model):
    class Kind(models.TextChoices):
        NEW_ORDER = "NEW_ORDER", "New Order"
        ORDER_UPDATE = "ORDER_UPDATE", "Order Update"
        RESERVATION = "RESERVATION", "Reservation"
        PAYMENT = "PAYMENT", "Payment"
        LOW_STOCK = "LOW_STOCK", "Low Stock"
        REVIEW = "REVIEW", "Review"
    kind = models.CharField(max_length=15, choices=Kind.choices)
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created_at"]
    def __str__(self): return f"{self.kind}: {self.message}"
