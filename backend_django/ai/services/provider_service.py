"""Provider orchestration: selection, health, discovery and safe fallback."""
from django.core.cache import cache
from django.conf import settings
from django.utils import timezone
import logging
from ..providers import get_ai_provider
from ..exceptions import AIConfigurationError, AIError, AIProviderError

HEALTH_TTL = 30
MODELS_TTL = 120
logger = logging.getLogger(__name__)


def _cache_get(key):
    """Read the optional cache without making provider operations depend on Redis."""
    try:
        return cache.get(key)
    except Exception as exc:
        # Cache is an optimization. A Redis outage must not turn model discovery
        # or health checks into HTTP 500 responses.
        logger.warning(
            "AI provider cache unavailable operation=get error_type=%s",
            type(exc).__name__,
        )
        return None


def _cache_set(key, value, timeout):
    """Write the optional cache; tolerate cache infrastructure outages."""
    try:
        cache.set(key, value, timeout)
    except Exception as exc:
        logger.warning(
            "AI provider cache unavailable operation=set error_type=%s",
            type(exc).__name__,
        )

class ProviderService:
    def __init__(self, user):
        self.user = user

    def invalidate(self, name):
        """Invalidate user-scoped provider health and model caches after config changes."""
        for key in (f"ai:health:{self.user.pk}:{name}", f"ai:models:{self.user.pk}:{name}"):
            try:
                cache.delete(key)
            except Exception as exc:
                logger.warning("AI provider cache invalidation failed operation=delete error_type=%s", type(exc).__name__)

    def provider(self, name):
        return get_ai_provider(name, user=self.user)

    def health(self, name, force=False):
        key=f"ai:health:{self.user.pk}:{name}"
        if not force:
            cached = _cache_get(key)
            if cached is not None:
                return cached
        try:
            result=self.provider(name).health_check()
        except AIError as exc:
            result = {
                "healthy": False,
                "provider": name,
                "error_code": exc.category,
                "retryable": exc.retryable,
                "provider_status": getattr(exc, "status_code", None),
            }
        except Exception:
            # Do not expose arbitrary exception text in health responses; an
            # unexpected exception may contain URLs, headers, or secret values.
            result = {"healthy": False, "provider": name, "error_code": "health_check_error", "retryable": False}
        result["checked_at"]=timezone.now().isoformat()
        _cache_set(key, result, HEALTH_TTL)
        return result

    def models(self, name, force=False):
        key=f"ai:models:{self.user.pk}:{name}"
        if not force:
            cached = _cache_get(key)
            if cached is not None:
                return cached
        result=self.provider(name).list_models()
        _cache_set(key, result, MODELS_TTL)
        return result

    def test(self, name, model=""):
        provider=self.provider(name)
        selected=model or getattr(provider,"default_model","")
        messages=[{"role":"user","content":"Reply with exactly: AI_CONNECTION_OK"}]
        result=provider.generate(messages,model=selected,temperature=0,max_tokens=32,timeout_seconds=10)
        return {"ok":bool(result.get("content")),"provider":result.get("provider"),"model":result.get("model"),"content":result.get("content","")}
