from django.urls import path

from websites_bookmark.api.views import (
    BookmarkFacetsView,
    BookmarkMetadataView,
    BookmarkReorderView,
    BookmarkSimilarView,
    BookmarkSiteDetailView,
    BookmarkSiteListCreateView,
    BookmarkVisitView,
)

app_name = "websites_bookmark"

urlpatterns = [
    path("", BookmarkSiteListCreateView.as_view(), name="list-create"),
    path("facets/", BookmarkFacetsView.as_view(), name="facets"),
    path("reorder/", BookmarkReorderView.as_view(), name="reorder"),
    path("<int:pk>/", BookmarkSiteDetailView.as_view(), name="detail"),
    path("<int:pk>/metadata/", BookmarkMetadataView.as_view(), name="metadata"),
    path("<int:pk>/similar/", BookmarkSimilarView.as_view(), name="similar"),
    path("<int:pk>/visit/", BookmarkVisitView.as_view(), name="visit"),
]
