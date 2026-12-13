"""System health and AI readiness are independent diagnostic dimensions."""
from django.db import connection
from django.conf import settings
from .provider_service import ProviderService
from ..models import AIProviderCredential


class AIDiagnostics:
    PROVIDERS = ("ollama", "openai", "gemini", "deepseek", "openrouter")

    def __init__(self, user):
        self.user = user

    def _configured(self, name):
        env_keys = {
            "openai": ("OPENAI_API_KEY",),
            "gemini": ("GEMINI_API_KEY", "GOOGLE_API_KEY"),
            "deepseek": ("DEEPSEEK_API_KEY",),
            "openrouter": ("OPENROUTER_API_KEY",),
        }
        if name == "ollama":
            return bool(getattr(settings, "OLLAMA_BASE_URL", "") or
                        getattr(settings, "AI_DEFAULT_PROVIDER", "") == "ollama")
        if any(bool(str(getattr(settings, key, "") or "").strip()) for key in env_keys.get(name, ())):
            return True
        return AIProviderCredential.objects.filter(
            user=self.user, provider=name, encrypted_api_key__gt=""
        ).exists()

    def run(self, *, inference_probe=False):
        system_checks = {}
        try:
            connection.ensure_connection()
            system_checks["database"] = {"ok": True, "status": "ok"}
        except Exception:
            system_checks["database"] = {"ok": False, "status": "error", "reason_code": "database_unavailable"}
        authenticated = bool(self.user and getattr(self.user, "is_authenticated", False))
        system_checks["authentication"] = {"ok": authenticated, "status": "ok" if authenticated else "unavailable"}
        system_ok = all(item.get("ok", False) for item in system_checks.values())

        providers = {}
        configured_count = reachable_count = inference_verified_count = 0
        if authenticated:
            service = ProviderService(self.user)
            for name in self.PROVIDERS:
                try:
                    configured = self._configured(name)
                    if not configured:
                        providers[name] = {"configured": False, "reachable": False, "status": "unavailable",
                                           "reason_code": "provider_not_configured"}
                        continue
                    health = service.health(name)
                    healthy = bool(health.get("healthy"))
                    providers[name] = {"configured": True, "reachable": healthy,
                                       "status": "reachable" if healthy else "unreachable"}
                    configured_count += 1
                    reachable_count += int(healthy)
                    if inference_probe and healthy:
                        try:
                            test = service.test(name)
                            verified = bool(test.get("ok"))
                        except Exception:
                            verified = False
                        providers[name]["inference_verified"] = verified
                        inference_verified_count += int(verified)
                except Exception:
                    providers[name] = {"configured": False, "reachable": False, "status": "unavailable",
                                       "reason_code": "provider_probe_failed"}
        else:
            providers = {name: {"configured": False, "reachable": False, "status": "unknown"}
                         for name in self.PROVIDERS}

        if not authenticated:
            readiness = "unknown"
        elif reachable_count == 0:
            readiness = "unavailable"
        elif inference_probe and inference_verified_count == 0:
            readiness = "degraded"
        elif reachable_count < configured_count:
            readiness = "degraded"
        else:
            readiness = "ready"
        ai_readiness = {
            "status": readiness,
            # Degraded means the system has a partial route, not full readiness.
            # Callers can inspect reachable_provider_count for partial service.
            "ready": readiness == "ready",
            "configured_provider_count": configured_count,
            "reachable_provider_count": reachable_count,
            "inference_verified": bool(inference_probe and inference_verified_count > 0),
            "inference_verified_provider_count": inference_verified_count,
            "providers": providers,
        }
        return {"system": {"ok": system_ok, "checks": system_checks},
                "ai_readiness": ai_readiness,
                # Explicit compatibility field; it describes system health only.
                "system_ok": system_ok}
