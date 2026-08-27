import io
import os
import qrcode
from django.conf import settings
from django.core.files.base import ContentFile
from django.db import models

class Table(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        OCCUPIED = "OCCUPIED", "Occupied"
        RESERVED = "RESERVED", "Reserved"
    number = models.PositiveIntegerField(unique=True)
    capacity = models.PositiveIntegerField(default=4)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.AVAILABLE)
    qr_code = models.ImageField(upload_to="tables/qr/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["number"]
    def __str__(self): return f"Table {self.number}"

    def save(self, *args, **kwargs):
        creating = self._state.adding
        super().save(*args, **kwargs)
        if creating and not self.qr_code:
            self._generate_qr()
            super().save(update_fields=["qr_code"])

    def _generate_qr(self):
        base = getattr(settings, "FRONTEND_URL", "http://localhost:5173")
        deep_link = f"{base}/scan?table={self.number}"
        img = qrcode.make(deep_link)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        self.qr_code.save(f"table_{self.number}.png", ContentFile(buf.getvalue()), save=False)


class DiningSession(models.Model):
    """Binds a logged-in customer to a physical table for the duration of a visit."""
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                 related_name="dining_sessions")
    table = models.ForeignKey(Table, on_delete=models.CASCADE, related_name="sessions")
    is_active = models.BooleanField(default=True)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.customer} @ Table {self.table.number}"

    @classmethod
    def open_for(cls, customer, table):
        """Close any prior active sessions for this customer, open a fresh one,
        and mark the table occupied."""
        from django.utils import timezone
        cls.objects.filter(customer=customer, is_active=True).update(
            is_active=False, ended_at=timezone.now())
        session = cls.objects.create(customer=customer, table=table)
        table.status = Table.Status.OCCUPIED
        table.save(update_fields=["status"])
        return session
