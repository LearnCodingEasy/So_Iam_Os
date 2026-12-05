from django.db import models

from social.models.common import User


class Message(models.Model):
    """A plain-text message. The sender is kept as NULL if the account is deleted,
    so the other participant's history is preserved."""

    conversation = models.ForeignKey("social.Conversation", on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(User, null=True, on_delete=models.SET_NULL, related_name="sent_social_messages")
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        indexes = [models.Index(fields=["conversation", "id"], name="social_message_conv_id_idx")]

    def __str__(self):
        return f"Message {self.pk}"
