
from rest_framework import serializers

from ai.models import AIConversation, AIMessage, AISettings


class AIMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIMessage
        fields = [
            "id",
            "role",
            "content",
            "provider",
            "model",
            "metadata",
            "created_at",
        ]


class AIConversationSerializer(serializers.ModelSerializer):
    messages = AIMessageSerializer(many=True, read_only=True)

    class Meta:
        model = AIConversation
        fields = [
            "id",
            "title",
            "provider",
            "model",
            "is_active",
            "archived_at",
            "deleted_at",
            "last_message_at",
            "message_count",
            "metadata",
            "created_at",
            "updated_at",
            "messages",
        ]


class AIChatSerializer(serializers.Serializer):
    message = serializers.CharField(
        required=True,
        allow_blank=False,
        trim_whitespace=True,
    )

    conversation_id = serializers.IntegerField(
        required=False,
        allow_null=True,
    )

    provider = serializers.ChoiceField(
        choices=AISettings.Provider.choices,
        required=False,
    )

    model = serializers.CharField(
        required=False,
        allow_blank=True,
    )

    system_prompt = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=8000,
    )

    temperature = serializers.FloatField(
        required=False,
        min_value=0,
        max_value=2,
    )

    max_tokens = serializers.IntegerField(
        required=False,
        min_value=1,
        max_value=200000,
    )

    idempotency_key = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=255,
    )

    task_type = serializers.CharField(required=False, default="chat", max_length=80)

    # Legacy clients keep their explicit provider behavior unless they opt in.
    use_task_routing = serializers.BooleanField(required=False, default=False)

    def validate_task_type(self, value):
        from ai.services.task_types import REGISTERED_TASK_TYPES, normalize_task_type
        normalized = normalize_task_type(value)
        if normalized == "chat" and value.strip().lower().replace("-", "_") not in {"chat", "chat_stream"}:
            raise serializers.ValidationError("Unsupported AI task type.")
        if normalized not in REGISTERED_TASK_TYPES:
            raise serializers.ValidationError("Unsupported AI task type.")
        return normalized
