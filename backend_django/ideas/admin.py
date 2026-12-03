from django.contrib import admin
from ideas.models import Idea


@admin.register(Idea)
class IdeaAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "user", "status", "priority", "updated_at")
    list_filter = ("status", "priority", "category")
    search_fields = ("title", "description", "user__email")
    readonly_fields = ("created_at", "updated_at", "converted_at", "archived_at")
