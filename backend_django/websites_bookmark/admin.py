from django.contrib import admin

from websites_bookmark.models import BookmarkSite


@admin.register(BookmarkSite)
class BookmarkSiteAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "link_kind",
        "user",
        "is_favorite",
        "sort_order",
        "updated_at",
    )
    list_filter = ("link_kind", "is_favorite", "open_in_new_tab")
    search_fields = ("title", "url", "notes")
    ordering = ("sort_order", "id")
    readonly_fields = ("created_at", "updated_at")
