from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404

from rest_framework import generics, permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from websites_bookmark.api.serializers import (
    BookmarkFilterSerializer,
    BookmarkMetadataSerializer,
    BookmarkReorderSerializer,
    BookmarkSiteSerializer,
)
from websites_bookmark.models import BookmarkSite
from websites_bookmark.services import (
    create_bookmark,
    delete_bookmark,
    reorder_bookmarks,
    update_bookmark,
    visible_bookmarks,
)


def raise_api_validation_error(exc):
    detail = getattr(exc, "message_dict", None) or exc.messages
    raise serializers.ValidationError(detail)


class BookmarkOwnerPermission(permissions.BasePermission):
    """السماح بالقراءة للروابط المشتركة، والكتابة لمالك الرابط فقط."""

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
    search = request.query_params.get("search", "")
    category = request.query_params.get("category", "")
    tag = request.query_params.get("tag", "")
    folder = request.query_params.get("folder", "")
    is_favorite = request.query_params.get("is_favorite")
    is_archived = request.query_params.get("is_archived")

    if search:
        queryset = queryset.filter(
            Q(title__icontains=search) | Q(url__icontains=search) | Q(notes__icontains=search)
        )
    if category:
        queryset = queryset.filter(category__iexact=category)
    if tag:
        queryset = queryset.filter(tags__icontains=tag)
    if folder:
        queryset = queryset.filter(folder__iexact=folder)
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
        user = self.request.user
        if user and user.is_authenticated:
            # Authenticated users can see all bookmarks (permission class handles authorization)
            queryset = BookmarkSite.objects.all()
        else:
            # Anonymous users only see shared bookmarks
            queryset = visible_bookmarks(user)
        return _apply_filters(queryset, self.request)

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


# للاستخدام إن احتجت اسمًا صريحًا للحالة الفارغة في clients.
EMPTY_RESPONSE_STATUS = status.HTTP_200_OK
