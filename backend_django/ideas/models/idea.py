from django.conf import settings
from django.db import models
from django.utils import timezone


class Idea(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        EXPLORING = "exploring", "Exploring"
        VALIDATED = "validated", "Validated"
        CONVERTED = "converted", "Converted"
        REJECTED = "rejected", "Rejected"
        ARCHIVED = "archived", "Archived"

    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ideas",
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=80, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.MEDIUM)
    tags = models.JSONField(default=list, blank=True)
    source = models.CharField(max_length=255, blank=True)
    source_url = models.URLField(blank=True)
    notes = models.TextField(blank=True)
    evaluation = models.JSONField(default=dict, blank=True)
    ai_proposal = models.JSONField(default=dict, blank=True)
    development_history = models.JSONField(default=list, blank=True)
    goal = models.ForeignKey(
        "goals.Goal", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="source_ideas",
    )
    project = models.ForeignKey(
        "projects.Project", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="source_ideas",
    )
    archived_at = models.DateTimeField(null=True, blank=True)
    converted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "-id"]
        indexes = [
            models.Index(fields=["user", "status"], name="ideas_idea_user_id_2f6f4b_idx"),
            models.Index(fields=["user", "priority"], name="ideas_idea_user_id_0b8a1c_idx"),
            models.Index(fields=["user", "-updated_at"], name="ideas_idea_user_id_8d9e1a_idx"),
        ]

    def __str__(self):
        return self.title

    def add_history(self, event, details=None):
        history = list(self.development_history or [])
        history.append({
            "event": str(event),
            "details": details or {},
            "at": timezone.now().isoformat(),
        })
        self.development_history = history[-100:]
