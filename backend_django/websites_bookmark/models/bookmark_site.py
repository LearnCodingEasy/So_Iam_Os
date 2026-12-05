from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from websites_bookmark.validators import validate_bookmark_url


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
    is_favorite = models.BooleanField(default=False)
    open_in_new_tab = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    # New fields for frontend integration
    category = models.CharField(max_length=100, blank=True, default="")
    tags = models.JSONField(default=list, blank=True)  # Array of tag strings
    folder = models.CharField(max_length=100, blank=True, default="")
    is_archived = models.BooleanField(default=False)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="bookmark_sites",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "id"]
        indexes = [
            models.Index(fields=["user", "sort_order"]),
            models.Index(fields=["is_favorite"]),
            models.Index(fields=["user", "is_archived"]),
            models.Index(fields=["category"]),
            models.Index(fields=["folder"]),
        ]

    def clean(self):
        super().clean()

        if self.link_kind and self.url:
            validate_bookmark_url(self.url, self.link_kind)

        if not isinstance(self.metadata, dict):
            raise ValidationError(
                {"metadata": "يجب أن تكون metadata كائن JSON."}
            )

        if not isinstance(self.tags, list):
            raise ValidationError(
                {"tags": "يجب أن تكون tags قائمة."}
            )

    def __str__(self):
        return self.title
