from django.contrib import admin

from websites_bookmark.models import BookmarkSite


@admin.register(BookmarkSite)
class BookmarkSiteAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "link_kind",
        "category",
        "folder",
        "user",
        "is_favorite",
        "is_archived",
        "sort_order",
        "updated_at",
    )
    list_filter = ("link_kind", "is_favorite", "is_archived", "open_in_new_tab", "category", "folder")
    search_fields = ("title", "url", "notes", "category", "folder")
    ordering = ("sort_order", "id")
    readonly_fields = ("created_at", "updated_at")
