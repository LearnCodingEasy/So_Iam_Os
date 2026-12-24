from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from websites_bookmark.models import BookmarkSite
from websites_bookmark.validators import (
    validate_alternatives,
    validate_bookmark_url,
)


class BookmarkAlternativeSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=160)
    url = serializers.CharField(max_length=2048)
    reason = serializers.CharField(max_length=300, required=False, allow_blank=True, default="")


class BookmarkSiteSerializer(serializers.ModelSerializer):
    alternatives = BookmarkAlternativeSerializer(many=True, required=False)

    class Meta:
        model = BookmarkSite
        fields = (
            "id",
            "title",
            "url",
            "link_kind",
            "dot_color",
            "favicon_url",
            "is_favorite",
            "is_shared",
            "open_in_new_tab",
            "sort_order",
            "visit_count",
            "last_visited_at",
            "notes",
            "metadata",
            "alternatives",
            "category",
            "tags",
            "folder",
            "is_archived",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "visit_count", "last_visited_at", "created_at", "updated_at")

    def validate(self, attrs):
        instance = getattr(self, "instance", None)

        url = attrs.get("url", getattr(instance, "url", None))
        link_kind = attrs.get("link_kind", getattr(instance, "link_kind", None))

        try:
            validate_bookmark_url(url, link_kind)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"url": exc.messages}) from exc

        favicon_url = attrs.get("favicon_url", getattr(instance, "favicon_url", ""))
        if favicon_url:
            try:
                validate_bookmark_url(favicon_url, "external")
            except DjangoValidationError as exc:
                raise serializers.ValidationError({"favicon_url": exc.messages}) from exc

        metadata = attrs.get("metadata", getattr(instance, "metadata", {}))
        if not isinstance(metadata, dict):
            raise serializers.ValidationError({"metadata": "يجب أن تكون metadata كائن JSON."})

        tags = attrs.get("tags", getattr(instance, "tags", []))
        if not isinstance(tags, list):
            raise serializers.ValidationError({"tags": "يجب أن تكون tags قائمة."})

        if "alternatives" in attrs:
            try:
                attrs["alternatives"] = validate_alternatives(attrs["alternatives"])
            except DjangoValidationError as exc:
                raise serializers.ValidationError({"alternatives": exc.messages}) from exc

        return attrs


class BookmarkMetadataSerializer(serializers.Serializer):
    metadata = serializers.JSONField()

    def validate_metadata(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("يجب أن تكون metadata كائن JSON.")
        return value


class BookmarkReorderSerializer(serializers.Serializer):
    ordered_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1),
        allow_empty=False,
    )

    def validate_ordered_ids(self, value):
        if len(value) != len(set(value)):
            raise serializers.ValidationError("لا يجوز تكرار معرّفات الروابط.")
        return value


class BookmarkFilterSerializer(serializers.Serializer):
    """Serializer for validating filter query parameters."""

    search = serializers.CharField(required=False, allow_blank=True)
    category = serializers.CharField(required=False, allow_blank=True)
    tag = serializers.CharField(required=False, allow_blank=True)
    folder = serializers.CharField(required=False, allow_blank=True)
    link_kind = serializers.ChoiceField(
        choices=("module", "external"),
        required=False,
    )
    ordering = serializers.CharField(required=False, allow_blank=True)
    is_favorite = serializers.BooleanField(required=False)
    is_archived = serializers.BooleanField(required=False)
    page = serializers.IntegerField(required=False, min_value=1)
    page_size = serializers.IntegerField(required=False, min_value=1, max_value=100)