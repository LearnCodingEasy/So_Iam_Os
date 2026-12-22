
from rest_framework import serializers

from ai.models import AISettings


class AISettingsSerializer(serializers.ModelSerializer):

    class Meta:
        model = AISettings

        fields = [
            "preferred_provider",
            "preferred_model",
            "default_prompt_profile",
            "context_enabled",
            "streaming_enabled",
            "temperature",
            "timeout_seconds",
            "fallback_enabled",
            "task_routing_policies",
            "max_context_tokens",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "created_at",
            "updated_at",
        ]

    def validate_timeout_seconds(self, value):
        if not 5 <= value <= 300:
            raise serializers.ValidationError(
                "Timeout must be between 5 and 300 seconds.")
        return value

    def validate_task_routing_policies(self, value):
        from ai.services.task_types import REGISTERED_TASK_TYPES
        from ai.providers.registry import SUPPORTED_PROVIDERS
        providers = frozenset(SUPPORTED_PROVIDERS)
        if not isinstance(value, dict):
            raise serializers.ValidationError(
                "Task routing policies must be an object.")
        cleaned = {}
        for task_type, policy in value.items():
            if task_type not in REGISTERED_TASK_TYPES or not isinstance(policy, dict):
                raise serializers.ValidationError(
                    f"Invalid task routing policy: {task_type}.")
            primary = policy.get("primary_provider")
            fallbacks = policy.get("fallback_providers", [])
            allowed = policy.get("allowed_providers", [])
            if primary is not None and primary not in providers:
                raise serializers.ValidationError(
                    f"Unsupported primary provider for {task_type}.")
            if not isinstance(fallbacks, list) or any(x not in providers for x in fallbacks):
                raise serializers.ValidationError(
                    f"Invalid fallback providers for {task_type}.")
            if not isinstance(allowed, list) or any(x not in providers for x in allowed):
                raise serializers.ValidationError(
                    f"Invalid allowed providers for {task_type}.")
            model_overrides = policy.get("model_overrides", {})
            if not isinstance(model_overrides, dict) or any(
                provider_name not in providers or not isinstance(
                    model_name, str)
                for provider_name, model_name in model_overrides.items()
            ):
                raise serializers.ValidationError(
                    f"Invalid model overrides for {task_type}.")
            if "enabled" in policy and not isinstance(policy["enabled"], bool):
                raise serializers.ValidationError(
                    f"Policy enabled flag must be boolean for {task_type}.")
            cleaned[task_type] = policy
        return cleaned

    def validate_default_prompt_profile(self, value):
        request = self.context.get("request")

        if (
            value
            and request
            and value.user_id != request.user.id
        ):
            raise serializers.ValidationError(
                "Prompt profile does not belong to the current user."
            )

        return value
