from django.db import models
from django.db.models.functions import Lower

from social.models.common import User


class SocialCategory(models.Model):
    """A user-defined internal section used to organise the user's saved people.

    Sections are private to their owner. Archiving a section keeps the row but
    detaches its people (see ``social.services.people.archive_category``).
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="social_categories")
    name = models.CharField(max_length=80)
    description = models.CharField(max_length=300, blank=True)
    archived_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name", "id"]
        constraints = [
            # One *active* section per (user, case-insensitive name); archived names are reusable.
            models.UniqueConstraint(
                Lower("name"),
                "user",
                condition=models.Q(archived_at__isnull=True),
                name="social_category_unique_active_name",
            )
        ]

    def __str__(self):
        return self.name

    @property
    def is_archived(self):
        return self.archived_at is not None
