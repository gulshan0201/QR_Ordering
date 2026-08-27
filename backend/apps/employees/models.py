from django.conf import settings
from django.db import models

class EmployeeProfile(models.Model):
    class Shift(models.TextChoices):
        MORNING = "MORNING", "Morning"
        EVENING = "EVENING", "Evening"
        NIGHT = "NIGHT", "Night"
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="employee_profile")
    position = models.CharField(max_length=60, blank=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shift = models.CharField(max_length=10, choices=Shift.choices, default=Shift.MORNING)
    joining_date = models.DateField(auto_now_add=True)
    def __str__(self): return f"Employee<{self.user.email}>"
