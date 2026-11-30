from django.core.exceptions import ValidationError as DjangoValidationError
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


class BookmarkSiteListCreateView(generics.ListCreateAPIView):
    serializer_class = BookmarkSiteSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return visible_bookmarks(self.request.user)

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


# للاستخدام إن احتجت اسمًا صريحًا للحالة الفارغة في clients.
EMPTY_RESPONSE_STATUS = status.HTTP_200_OK
