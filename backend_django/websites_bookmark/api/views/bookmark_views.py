from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404

from rest_framework import generics, permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from websites_bookmark.api.serializers import (
    BookmarkMetadataSerializer,
    BookmarkReorderSerializer,
    BookmarkSiteSerializer,
)
from websites_bookmark.models import BookmarkSite
from websites_bookmark.services import (
    create_bookmark,
    delete_bookmark,
    get_bookmark_facets,
    get_similar_bookmarks,
    record_bookmark_visit,
    reorder_bookmarks,
    update_bookmark,
    visible_bookmarks,
)


def raise_api_validation_error(exc):
    detail = getattr(exc, "message_dict", None) or exc.messages
    raise serializers.ValidationError(detail)


class BookmarkOwnerPermission(permissions.BasePermission):
    """السماح بالقراءة للروابط المرئية، والكتابة لمالك الرابط فقط."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        return bool(
            request.user
            and request.user.is_authenticated
            and obj.user_id == request.user.id
        )


def _apply_filters(queryset, request):
    """Apply filter query parameters to queryset."""
    search = (request.query_params.get("search") or "").strip()
    category = (request.query_params.get("category") or "").strip()
    tag = (request.query_params.get("tag") or "").strip().lower()
    folder = (request.query_params.get("folder") or "").strip()
    link_kind = (request.query_params.get("link_kind") or "").strip()
    is_favorite = request.query_params.get("is_favorite")
    is_archived = request.query_params.get("is_archived")

    if search:
        queryset = queryset.filter(
            Q(title__icontains=search)
            | Q(url__icontains=search)
            | Q(notes__icontains=search)
            | Q(category__icontains=search)
        )
    if category:
        queryset = queryset.filter(category__iexact=category)
    if tag:
        queryset = queryset.filter(tags__contains=[tag])
    if folder:
        queryset = queryset.filter(folder__iexact=folder)
    if link_kind in ("module", "external"):
        queryset = queryset.filter(link_kind=link_kind)
    if is_favorite is not None:
        is_fav = is_favorite.lower() in ("true", "1", "yes")
        queryset = queryset.filter(is_favorite=is_fav)
    if is_archived is not None:
        is_arch = is_archived.lower() in ("true", "1", "yes")
        queryset = queryset.filter(is_archived=is_arch)

    return queryset


class BookmarkSiteListCreateView(generics.ListCreateAPIView):
    serializer_class = BookmarkSiteSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = visible_bookmarks(self.request.user)
        return _apply_filters(queryset, self.request)

    def perform_create(self, serializer):
        try:
            serializer.instance = create_bookmark(
                user=self.request.user,
                data=serializer.validated_data,
            )
        except DjangoValidationError as exc:
            raise_api_validation_error(exc)


class BookmarkSiteDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BookmarkSiteSerializer
    permission_classes = [
        permissions.IsAuthenticatedOrReadOnly,
        BookmarkOwnerPermission,
    ]

    def get_queryset(self):
        return visible_bookmarks(self.request.user)

    def perform_update(self, serializer):
        try:
            serializer.instance = update_bookmark(
                bookmark=serializer.instance,
                data=serializer.validated_data,
            )
        except DjangoValidationError as exc:
            raise_api_validation_error(exc)

    def perform_destroy(self, instance):
        delete_bookmark(bookmark=instance)


class BookmarkMetadataView(APIView):
    permission_classes = [
        permissions.IsAuthenticatedOrReadOnly,
        BookmarkOwnerPermission,
    ]

    def patch(self, request, pk):
        bookmark = get_object_or_404(visible_bookmarks(request.user), pk=pk)
        self.check_object_permissions(request, bookmark)

        serializer = BookmarkMetadataSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            updated = update_bookmark(
                bookmark=bookmark,
                data=serializer.validated_data,
            )
        except DjangoValidationError as exc:
            raise_api_validation_error(exc)

        return Response(BookmarkSiteSerializer(updated).data)


class BookmarkReorderView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request):
        serializer = BookmarkReorderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            bookmarks = reorder_bookmarks(
                user=request.user,
                ordered_ids=serializer.validated_data["ordered_ids"],
            )
        except DjangoValidationError as exc:
            raise_api_validation_error(exc)

        return Response(BookmarkSiteSerializer(bookmarks, many=True).data)


class BookmarkFacetsView(APIView):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get(self, request):
        return Response(get_bookmark_facets(request.user))


class BookmarkSimilarView(APIView):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get(self, request, pk):
        bookmark = get_object_or_404(visible_bookmarks(request.user), pk=pk)
        limit_raw = request.query_params.get("limit", "6")
        try:
            limit = max(1, min(int(limit_raw), 20))
        except ValueError:
            limit = 6

        payload = get_similar_bookmarks(
            bookmark=bookmark,
            user=request.user,
            limit=limit,
        )
        return Response(payload)


class BookmarkVisitView(APIView):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def post(self, request, pk):
        bookmark = get_object_or_404(visible_bookmarks(request.user), pk=pk)
        updated = record_bookmark_visit(bookmark=bookmark)
        return Response(
            {
                "id": updated.id,
                "visit_count": updated.visit_count,
                "last_visited_at": updated.last_visited_at,
            }
        )


EMPTY_RESPONSE_STATUS = status.HTTP_200_OK
