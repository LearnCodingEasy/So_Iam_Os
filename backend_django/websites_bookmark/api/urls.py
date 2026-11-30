from django.urls import path

from websites_bookmark.api.views import (
    BookmarkMetadataView,
    BookmarkReorderView,
    BookmarkSiteDetailView,
    BookmarkSiteListCreateView,
)

app_name = "websites_bookmark"

urlpatterns = [
    path("", BookmarkSiteListCreateView.as_view(), name="list-create"),
    path("reorder/", BookmarkReorderView.as_view(), name="reorder"),
    path("<int:pk>/", BookmarkSiteDetailView.as_view(), name="detail"),
    path("<int:pk>/metadata/", BookmarkMetadataView.as_view(), name="metadata"),
]
