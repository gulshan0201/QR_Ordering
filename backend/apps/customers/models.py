from django.conf import settings
from django.db import models

class CustomerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="customer_profile")
    loyalty_points = models.PositiveIntegerField(default=0)
    join_date = models.DateField(auto_now_add=True)
    def __str__(self): return f"Customer<{self.user.email}>"
