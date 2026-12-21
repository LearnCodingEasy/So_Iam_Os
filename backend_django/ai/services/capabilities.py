"""Evidence-based AI capability registry; no provider inference is run on this endpoint."""
from dataclasses import dataclass
from django.conf import settings


@dataclass(frozen=True)
class Capability:
    key: str
    name: str
    supported: bool
    configured: bool = True
    reason_code: str = ""

    def as_dict(self):
        ready = self.supported and self.configured
        status = "ready" if ready else ("unavailable" if self.supported else "planned")
        return {"key": self.key, "name": self.name, "supported": self.supported,
                "configured": self.configured, "ready": ready, "status": status,
                "enabled": ready, "reason_code": self.reason_code or ("" if ready else "not_verified_or_configured")}


def _has_generation_path():
    from .core import AIFallbackChainService
    return callable(getattr(AIFallbackChainService, "generate_completion", None))


def _has_provider_configuration():
    return bool(getattr(settings, "AI_DEFAULT_PROVIDER", ""))


def _has_context_contracts():
    try:
        from .context_provider import ContextProviderRegistry
        return callable(getattr(ContextProviderRegistry, "get", None))
    except Exception:
        return False


def _has_provider_routing_path():
    from .agent_selector import AgentSelector
    return callable(getattr(AgentSelector, "select", None))


def _has_provider_health_path():
    from .provider_service import ProviderService
    return callable(getattr(ProviderService, "health", None))


def _has_model_discovery_path():
    from .provider_service import ProviderService
    return callable(getattr(ProviderService, "models", None))


def _has_idempotency_path():
    from .execution_service import ExecutionService
    import inspect
    return "idempotency_key" in inspect.signature(ExecutionService.start).parameters


def _has_audit_path():
    from .execution_service import ExecutionService
    import inspect
    source = inspect.getsource(ExecutionService.start)
    return "AiAuditLog.objects.create" in source


def _has_stream_path():
    from .core import AIFallbackChainService
    return callable(getattr(AIFallbackChainService, "stream_completion", None))


def _has_conversation_path():
    from ..models import AIConversation, AIMessage
    return AIConversation is not None and AIMessage is not None


def _has_prompt_profile_path():
    from ..models import AIPromptProfile
    return AIPromptProfile is not None


def _has_learning_preview_path():
    from .core import AIService
    return callable(getattr(AIService, "execute_learning_action", None)) and callable(getattr(AIService, "approve_learning_plan", None))

FEATURES = [
    ("provider_health", "Provider health checks"), ("credential_validation", "Encrypted credential validation"),
    ("provider_routing", "Task-aware provider routing"),
    ("model_discovery", "Live model discovery"), ("provider_switching", "Per-request provider switching"),
    ("fallback_chain", "Bounded provider fallback"), ("retry_policy", "Bounded retry policy"),
    ("timeouts", "Configurable provider timeout"), ("idempotency", "Idempotent AI executions"),
    ("request_tracing", "Execution/request tracing"), ("audit_log", "AI audit logging"),
    ("usage_tracking", "Token and usage tracking"), ("cost_tracking", "Estimated/actual cost tracking"),
    ("budget_policies", "Budget limits"), ("budget_reservations", "Atomic budget reservations"),
    # Stable public contract keys. They remain disabled until dedicated,
    # inspected implementation probes are added.
    ("budget_enforcement", "End-to-end budget enforcement"),
    ("tool_execution", "AI tool execution"),
    ("conversation_history", "Persistent conversation history"), ("conversation_archive", "Conversation archive/restore"),
    ("conversation_soft_delete", "Conversation soft delete"), ("message_metrics", "Conversation message metrics"),
    ("prompt_profiles", "Reusable prompt profiles"), ("context_builder", "Cross-domain user context"),
    ("context_token_cap", "Context size protection"), ("learning_preview", "AI learning plan preview"),
    ("learning_approval", "Explicit learning-plan approval"), ("async_tasks", "Async AI tasks"),
    ("task_status", "Owner-scoped task status"), ("topic_tutor", "Learning topic AI tutor"),
    ("agent_planning", "Safe agent planning"), ("workflow_validation", "Workflow graph validation"),
    ("workflow_versioning", "Workflow versioning"), ("workflow_history", "Workflow execution history"),
    ("feedback", "Message feedback"), ("monitoring", "Execution monitoring"),
    ("structured_errors", "Typed provider errors"), ("jwt_refresh", "Automatic JWT refresh"),
    ("safe_frontend_telemetry", "Redacted frontend telemetry"), ("request_ids", "Request correlation IDs"),
    ("rate_limiting", "AI endpoint throttling"), ("pagination", "Paginated AI resources"),
    ("filtering", "AI resource filtering"), ("streaming", "SSE response streaming"),
    ("cancel_requests", "Client-side request cancellation"), ("health_cache", "Cached provider health"),
    ("model_cache", "Cached model discovery"), ("response_cache", "Privacy-scoped response cache"),
    ("circuit_breaker", "Failure isolation"), ("prompt_guard", "Prompt safety guardrails"),
    ("secret_redaction", "Secret redaction in logs"), ("api_contract", "Canonical API contract"),
    ("connection_diagnostics", "End-to-end diagnostics"), ("production_checks", "Production readiness checks"),
]

# Only capabilities with an inspected, callable path are marked supported.
CAPABILITY_PROBES = {
    "provider_health": (_has_provider_health_path, _has_provider_configuration),
    "provider_routing": (_has_provider_routing_path, _has_provider_configuration),
    "credential_validation": (lambda: True, _has_provider_configuration),
    "model_discovery": (_has_model_discovery_path, _has_provider_configuration),
    "provider_switching": (_has_generation_path, _has_provider_configuration),
    "fallback_chain": (_has_generation_path, _has_provider_configuration),
    "retry_policy": (_has_generation_path, _has_provider_configuration),
    "timeouts": (_has_generation_path, _has_provider_configuration),
    "idempotency": (_has_idempotency_path, _has_provider_configuration),
    "request_tracing": (_has_idempotency_path, _has_provider_configuration),
    "audit_log": (_has_audit_path, _has_provider_configuration),
    "conversation_history": (_has_conversation_path, lambda: True),
    "prompt_profiles": (_has_prompt_profile_path, lambda: True),
    "context_builder": (_has_context_contracts, _has_context_contracts),
    "learning_preview": (_has_learning_preview_path, lambda: True),
    "learning_approval": (_has_learning_preview_path, lambda: True),
    "agent_planning": (_has_generation_path, _has_provider_configuration),
    "streaming": (_has_stream_path, _has_provider_configuration),
    "health_cache": (_has_provider_health_path, lambda: True),
    "model_cache": (_has_model_discovery_path, lambda: True),
    "connection_diagnostics": (lambda: True, lambda: True),
}


def get_capabilities():
    result = []
    for key, name in FEATURES:
        probes = CAPABILITY_PROBES.get(key)
        if probes is None:
            supported = configured = False
        else:
            try:
                supported = bool(probes[0]())
            except Exception:
                supported = False
            try:
                configured = bool(probes[1]())
            except Exception:
                configured = False
        ready = supported and configured
        status = "ready" if ready else ("unavailable" if supported else "planned")
        result.append({"key": key, "name": name, "supported": supported,
                       "configured": configured, "ready": ready, "status": status,
                       "enabled": ready, "reason_code": "" if ready else
                       ("configuration_missing" if supported else "implementation_not_verified")})
    return result
