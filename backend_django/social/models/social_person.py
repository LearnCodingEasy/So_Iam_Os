from django.db import models

from social.models.common import User


class SocialPerson(models.Model):
    """An *external* person or social profile the user wants to keep track of.

    This is deliberately NOT a registered SO_IAM_OS account: there is no link to
    ``AUTH_USER_MODEL`` beyond the owner. Saving a ``profile_url`` does not mean
    the app is connected to that platform; it is only a reference the user typed.
    """

    class Platform(models.TextChoices):
        LINKEDIN = "linkedin", "LinkedIn"
        X = "x", "X (Twitter)"
        FACEBOOK = "facebook", "Facebook"
        INSTAGRAM = "instagram", "Instagram"
        YOUTUBE = "youtube", "YouTube"
        TIKTOK = "tiktok", "TikTok"
        GITHUB = "github", "GitHub"
        WEBSITE = "website", "Website / blog"
        OTHER = "other", "Other"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="social_people")
    category = models.ForeignKey(
        "social.SocialCategory",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="people",
    )
    name = models.CharField(max_length=150)
    platform = models.CharField(max_length=20, choices=Platform.choices, blank=True)
    profile_url = models.URLField(max_length=500, blank=True)
    industry = models.CharField(max_length=120, blank=True)
    tags = models.JSONField(default=list, blank=True)
    notes = models.TextField(blank=True)
    archived_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name", "id"]
        indexes = [
            models.Index(fields=["user", "archived_at"], name="social_person_user_arch_idx"),
            models.Index(fields=["user", "category"], name="social_person_user_cat_idx"),
        ]
        constraints = [
            # The same profile URL cannot be saved twice among a user's active people.
            models.UniqueConstraint(
                fields=["user", "profile_url"],
                condition=models.Q(archived_at__isnull=True) & ~models.Q(profile_url=""),
                name="social_person_unique_active_url",
            )
        ]

    def __str__(self):
        return self.name

    @property
    def is_archived(self):
        return self.archived_at is not None
