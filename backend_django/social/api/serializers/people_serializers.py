from rest_framework import serializers

from core.api.owned import ensure_owned, scope_related_fields
from social.models import SocialCategory, SocialPerson
from social.services import people as people_service


class SocialCategorySerializer(serializers.ModelSerializer):
    people_count = serializers.IntegerField(read_only=True, default=0)
    is_archived = serializers.BooleanField(read_only=True)

    class Meta:
        model = SocialCategory
        fields = ["id", "name", "description", "people_count", "is_archived", "archived_at", "created_at", "updated_at"]
        read_only_fields = ["id", "archived_at", "created_at", "updated_at"]

    def validate_name(self, value):
        value = " ".join(value.split())
        if not value:
            raise serializers.ValidationError("Enter a section name.")
        user = self.context["request"].user
        clash = SocialCategory.objects.filter(user=user, archived_at__isnull=True, name__iexact=value)
        if self.instance is not None:
            clash = clash.exclude(pk=self.instance.pk)
        if clash.exists():
            raise serializers.ValidationError("You already have a section with this name.")
        return value


class SocialPersonSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(
        queryset=SocialCategory.objects.filter(archived_at__isnull=True), allow_null=True, required=False
    )
    category_name = serializers.CharField(source="category.name", read_only=True, default=None)
    platform_display = serializers.CharField(source="get_platform_display", read_only=True)
    is_archived = serializers.BooleanField(read_only=True)
    profile_url = serializers.CharField(max_length=500, allow_blank=True, required=False)
    tags = serializers.ListField(child=serializers.CharField(allow_blank=True), required=False)
    notes = serializers.CharField(max_length=5000, allow_blank=True, required=False)

    class Meta:
        model = SocialPerson
        fields = [
            "id", "name", "platform", "platform_display", "profile_url", "industry", "tags", "notes",
            "category", "category_name", "is_archived", "archived_at", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "archived_at", "created_at", "updated_at"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if request is not None and request.user.is_authenticated:
            scope_related_fields(self.fields, request.user, {"category": "user"})

    def validate_profile_url(self, value):
        try:
            return people_service.normalize_url(value)
        except people_service.UrlError as exc:
            raise serializers.ValidationError(str(exc))

    def validate_tags(self, value):
        try:
            return people_service.normalize_tags(value)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc))

    def validate(self, attrs):
        user = self.context["request"].user
        ensure_owned(attrs.get("category"), user, "category")
        url = attrs.get("profile_url", self.instance.profile_url if self.instance else "")
        archived = self.instance is not None and self.instance.archived_at is not None
        if url and not archived:
            exclude = self.instance.pk if self.instance else None
            if people_service.person_url_conflict(user, url, exclude_pk=exclude):
                raise serializers.ValidationError({"profile_url": "You already saved a person with this link."})
        return attrs
