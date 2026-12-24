from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from websites_bookmark.validators import (
    validate_alternatives,
    validate_bookmark_url,
)


class BookmarkSite(models.Model):
    class LinkKind(models.TextChoices):
        MODULE = "module", "Module"
        EXTERNAL = "external", "External"

    title = models.CharField(max_length=160)
    url = models.CharField(max_length=2048)
    link_kind = models.CharField(
        max_length=10,
        choices=LinkKind.choices,
    )

    dot_color = models.CharField(max_length=32, blank=True, default="")
    favicon_url = models.CharField(max_length=2048, blank=True, default="")
    is_favorite = models.BooleanField(default=False)
    is_shared = models.BooleanField(default=False)
    open_in_new_tab = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)
    visit_count = models.PositiveIntegerField(default=0)
    last_visited_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, default="")

    metadata = models.JSONField(default=dict, blank=True)
    alternatives = models.JSONField(default=list, blank=True)

    category = models.CharField(max_length=100, blank=True, default="")
    tags = models.JSONField(default=list, blank=True)
    folder = models.CharField(max_length=100, blank=True, default="")
    is_archived = models.BooleanField(default=False)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookmark_sites",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "id"]
        indexes = [
            models.Index(
                fields=["user", "is_archived", "sort_order"],
                name="bookmark_user_archive_sort_idx",
            ),
            models.Index(
                fields=["user", "is_favorite"],
                name="bookmark_user_favorite_idx",
            ),
            models.Index(
                fields=["user", "category"],
                name="bookmark_user_category_idx",
            ),
            models.Index(
                fields=["user", "folder"],
                name="bookmark_user_folder_idx",
            ),
            models.Index(
                fields=["is_shared", "category"],
                name="bookmark_shared_cat_idx",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(link_kind__in=["module", "external"]),
                name="bookmark_valid_link_kind",
            ),
        ]

    def clean(self):
        super().clean()

        self.title = (self.title or "").strip()
        self.url = (self.url or "").strip()
        self.category = (self.category or "").strip()
        self.folder = (self.folder or "").strip()
        self.favicon_url = (self.favicon_url or "").strip()

        if not self.title:
            raise ValidationError({"title": "العنوان لا يمكن أن يكون فارغًا."})

        if self.link_kind and self.url:
            validate_bookmark_url(self.url, self.link_kind)

        if self.favicon_url:
            validate_bookmark_url(self.favicon_url, "external")

        if not isinstance(self.metadata, dict):
            raise ValidationError(
                {"metadata": "يجب أن تكون metadata كائن JSON."})

        if not isinstance(self.tags, list):
            raise ValidationError({"tags": "يجب أن تكون tags قائمة."})

        normalized_tags = []
        for tag in self.tags:
            if not isinstance(tag, str) or not tag.strip() or len(tag.strip()) > 50:
                raise ValidationError(
                    {"tags": "كل tag يجب أن يكون نصًا غير فارغ وبحد أقصى 50 حرفًا."}
                )
            cleaned_tag = tag.strip().lower()
            if cleaned_tag not in normalized_tags:
                normalized_tags.append(cleaned_tag)
        self.tags = normalized_tags

        try:
            self.alternatives = validate_alternatives(self.alternatives)
        except ValidationError as exc:
            raise ValidationError({"alternatives": exc.messages}) from exc

    def __str__(self):
        return self.title
