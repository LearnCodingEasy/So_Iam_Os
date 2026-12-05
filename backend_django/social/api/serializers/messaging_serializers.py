from rest_framework import serializers

PREVIEW_LENGTH = 140


def minimal_user(user):
    """Least-exposure view of another user: no email, skills or presence."""
    if user is None:
        return {"id": None, "full_name": "Deleted user", "avatar_url": None}
    return {"id": str(user.pk), "full_name": user.full_name, "avatar_url": user.avatar_url}


class MessageSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    conversation = serializers.UUIDField(source="conversation_id")
    content = serializers.CharField()
    created_at = serializers.DateTimeField()
    sender = serializers.SerializerMethodField()
    is_mine = serializers.SerializerMethodField()

    def get_sender(self, obj):
        return minimal_user(obj.sender)

    def get_is_mine(self, obj):
        return obj.sender_id is not None and obj.sender_id == self.context["request"].user.pk


class SendMessageSerializer(serializers.Serializer):
    content = serializers.CharField(allow_blank=True, trim_whitespace=False)


def conversation_payload(participation, other_user, last_message, request):
    return {
        "id": str(participation.conversation_id),
        "other_user": minimal_user(other_user),
        "last_message": None
        if last_message is None
        else {
            "id": last_message.pk,
            "preview": last_message.content[:PREVIEW_LENGTH],
            "created_at": last_message.created_at,
            "is_mine": last_message.sender_id == request.user.pk,
        },
        "unread_count": getattr(participation, "unread", 0),
        "last_message_at": participation.conversation.last_message_at,
    }
