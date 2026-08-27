from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from .models import User


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile(sender, instance, created, **kwargs):
    """Auto-create the matching profile when a user is created."""
    if not created:
        return
    from apps.customers.models import CustomerProfile
    from apps.employees.models import EmployeeProfile
    if instance.role == User.Role.CUSTOMER:
        CustomerProfile.objects.get_or_create(user=instance)
    elif instance.is_staff_role:
        EmployeeProfile.objects.get_or_create(user=instance)
