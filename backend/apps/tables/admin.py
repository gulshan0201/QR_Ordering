from django.contrib import admin
from .models import Table, DiningSession
admin.site.register(Table)
@admin.register(DiningSession)
class DiningSessionAdmin(admin.ModelAdmin):
    list_display = ["customer", "table", "is_active", "started_at", "ended_at"]
    list_filter = ["is_active"]
