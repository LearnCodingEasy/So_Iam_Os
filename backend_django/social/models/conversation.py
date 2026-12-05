import uuid

from django.db import models

from social.models.common import User


class Conversation(models.Model):
    """A private conversation between registered users.

    Today only 1-to-1 conversations exist. ``direct_key`` (the two user ids, sorted)
    is unique, so the same pair can never end up with two conversations, even under
    concurrent requests. It is NULL for any future group conversation.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    direct_key = models.CharField(max_length=73, null=True, blank=True, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_message_at = models.DateTimeField(null=True, blank=True, db_index=True)

    class Meta:
        ordering = ["-last_message_at", "-created_at"]

    def __str__(self):
        return f"Conversation {self.pk}"


class ConversationParticipant(models.Model):
    """Membership + read state. ``last_read_message_id`` is the highest message id this user has read."""

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="participants")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="conversation_memberships")
    last_read_message_id = models.PositiveBigIntegerField(default=0)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["conversation", "user"], name="social_participant_unique_member")
        ]
        indexes = [models.Index(fields=["user", "conversation"], name="social_part_user_conv_idx")]

    def __str__(self):
        return f"{self.user_id} in {self.conversation_id}"
