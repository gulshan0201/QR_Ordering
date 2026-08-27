import random
from datetime import timedelta
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    """Supports both email (staff) and phone-only (customer) users."""
    use_in_migrations = True

    def _create_user(self, email, password, **extra):
        if not email:
            raise ValueError("Email is required for staff users")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("role", User.Role.ADMIN)
        return self._create_user(email, password, **extra)

    def get_or_create_customer(self, phone, **extra):
        """Phone-only customer — no usable password (logs in via OTP)."""
        user = self.filter(phone=phone).first()
        if user:
            return user, False
        user = self.model(phone=phone, role=User.Role.CUSTOMER, **extra)
        user.set_unusable_password()
        user.save(using=self._db)
        return user, True


class User(AbstractUser):
    """Custom user. Staff log in with email+password; customers with phone+OTP."""

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        MANAGER = "MANAGER", "Manager"
        CHEF = "CHEF", "Chef"
        WAITER = "WAITER", "Waiter"
        CASHIER = "CASHIER", "Cashier"
        CUSTOMER = "CUSTOMER", "Customer"

    username = None
    # email is required for staff, null for phone-only customers
    email = models.EmailField(unique=True, null=True, blank=True)
    # phone is the login identifier for customers
    phone = models.CharField(max_length=20, unique=True, null=True, blank=True)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.CUSTOMER)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return f"{self.email or self.phone} ({self.role})"

    @property
    def is_staff_role(self):
        return self.role in {
            self.Role.ADMIN, self.Role.MANAGER,
            self.Role.CHEF, self.Role.WAITER, self.Role.CASHIER,
        }

    @property
    def display_name(self):
        full = f"{self.first_name} {self.last_name}".strip()
        return full or self.email or self.phone


class PhoneOTP(models.Model):
    """One-time password for phone-based customer login."""
    phone = models.CharField(max_length=20, db_index=True)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_verified = models.BooleanField(default=False)
    attempts = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["-created_at"]

    @classmethod
    def issue(cls, phone, ttl_minutes=5):
        """Invalidate old codes for this phone and create a fresh one."""
        cls.objects.filter(phone=phone, is_verified=False).delete()
        code = f"{random.randint(0, 999999):06d}"
        return cls.objects.create(
            phone=phone, code=code,
            expires_at=timezone.now() + timedelta(minutes=ttl_minutes),
        )

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at
