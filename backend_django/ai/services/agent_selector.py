"""Permission-aware, task-policy-aware deterministic provider selection."""
from dataclasses import dataclass, field
from typing import Any
from django.conf import settings
from ..models import AISettings
from .task_types import normalize_task_type
from ..providers.registry import SUPPORTED_PROVIDERS

ALLOWED_PROVIDERS = frozenset(SUPPORTED_PROVIDERS)


@dataclass(frozen=True)
class AgentSelection:
    provider: str
    model: str
    reason: str
    task_type: str = "chat"
    fallback_providers: tuple[str, ...] = field(default_factory=tuple)
    policy_source: str = "default"
    fallback_enabled: bool = True


class AgentSelector:
    """Resolve a task-specific preference without granting permissions or bypassing fallback kill-switches."""

    @staticmethod
    def select(*, user: Any, message: str = "", provider: str | None = None,
               model: str | None = None, task_type: str = "chat") -> AgentSelection:
        task_type = normalize_task_type(task_type)
        configured = str(getattr(settings, "AI_DEFAULT_PROVIDER",
                         "ollama") or "ollama").strip().lower()
        requested_model = (model or "").strip()
        preferred_model = ""
        policy = {}
        fallback_enabled = True
        policy_source = "system_default"
        prefs = None
        if user is not None and getattr(user, "is_authenticated", False):
            prefs = AISettings.objects.filter(user=user).first()
            if prefs:
                configured = (
                    prefs.preferred_provider or configured).strip().lower()
                preferred_model = str(prefs.preferred_model or "").strip()
                fallback_enabled = bool(prefs.fallback_enabled)
                policy = (prefs.task_routing_policies or {}).get(task_type, {})
                if not isinstance(policy, dict):
                    policy = {}
                if policy:
                    policy_source = "user_task_policy"
                else:
                    policy_source = "user_default"

        configured_allowed = (
            policy["allowed_providers"]
            if "allowed_providers" in policy
            else ALLOWED_PROVIDERS
        )
        if not isinstance(configured_allowed, (list, tuple, set, frozenset)):
            raise ValueError(
                f"Invalid allowed-provider policy for task '{task_type}'.")
        if any(not isinstance(item, str) for item in configured_allowed):
            raise ValueError(
                f"Invalid allowed-provider policy for task '{task_type}'.")
        allowed = {item.strip().lower() for item in configured_allowed}
        allowed &= ALLOWED_PROVIDERS
        primary = policy.get("primary_provider") or configured
        # An explicit request is an override only when permitted by the task policy.
        requested = (provider or "").strip().lower()
        selected = requested or primary
        if selected not in ALLOWED_PROVIDERS:
            raise ValueError(f"Unsupported AI provider: {selected}")
        if selected not in allowed:
            raise ValueError(
                f"Provider '{selected}' is not allowed for task '{task_type}'.")

        model_overrides = policy.get("model_overrides") or {}
        if not isinstance(model_overrides, dict):
            raise ValueError(
                f"Invalid model override policy for task '{task_type}'.")
        # A global/conversation model belongs to its provider. Do not silently
        # send it to a task-specific provider unless the user explicitly chose
        # that provider/model or the task policy defines a model override.
        # An explicitly supplied model belongs to the provider selected by the
        # request and must win over task-policy defaults. Policy overrides are
        # defaults only when the request did not specify a model.
        if requested_model:
            selected_model = requested_model
        elif selected in model_overrides:
            selected_model = str(model_overrides[selected] or "").strip()
        elif selected == configured:
            selected_model = preferred_model or requested_model
        else:
            selected_model = ""
        fallbacks = []
        configured_fallbacks = policy.get("fallback_providers", [])
        # Fallbacks are ordered by policy; unordered sets are not accepted.
        if not isinstance(configured_fallbacks, (list, tuple)):
            raise ValueError(
                f"Invalid fallback-provider policy for task '{task_type}'.")
        if fallback_enabled and policy.get("enabled", True):
            for candidate in configured_fallbacks:
                candidate = str(candidate).strip().lower()
                if candidate in allowed and candidate != selected and candidate not in fallbacks:
                    fallbacks.append(candidate)
        return AgentSelection(
            provider=selected,
            model=selected_model,
            reason=f"task policy resolved for {task_type} ({policy_source})",
            task_type=task_type,
            fallback_providers=tuple(fallbacks),
            policy_source=policy_source,
            fallback_enabled=fallback_enabled,
        )
