from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, PhoneOTP


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    ordering = ["id"]
    list_display = ["id", "email", "phone", "role", "first_name", "is_staff"]
    list_filter = ["role", "is_staff", "is_active"]
    search_fields = ["email", "phone", "first_name", "last_name"]
    fieldsets = (
        (None, {"fields": ("email", "phone", "password")}),
        ("Personal", {"fields": ("first_name", "last_name", "role")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "password1", "password2", "role")}),
    )


@admin.register(PhoneOTP)
class PhoneOTPAdmin(admin.ModelAdmin):
    list_display = ["phone", "code", "is_verified", "attempts", "created_at", "expires_at"]
