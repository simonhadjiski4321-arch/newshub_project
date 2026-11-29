from django.contrib import admin

from .models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("id", "reason", "status", "reporter", "created_at")
    list_filter = ("status", "reason", "created_at")
    search_fields = ("reporter__username", "details", "moderator_notes")
    readonly_fields = ("created_at",)
