import requests
from django.conf import settings
from ..exceptions import AIConfigurationError, AIProviderError, AIResponseError
from .base import BaseAIProvider, _provider_http_error
from .openai import OpenAIProvider

class OpenRouterProvider(OpenAIProvider):
    name = "openrouter"

    def __init__(self, user=None):
        BaseAIProvider.__init__(self, user)
        self.api_key = self._user_api_key() or getattr(
            settings, "OPENROUTER_API_KEY", "")
        self.base_url = self._validated_base_url(getattr(settings, "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"))
        self.default_model = str(self._configured_value("model", getattr(settings, "OPENROUTER_MODEL", "openai/gpt-4o-mini"))).strip()
        if not self.api_key:
            raise AIConfigurationError("OpenRouter API key is not configured.")

    def list_models(self):
        try:
            response = requests.get(
                f"{self.base_url.rstrip('/')}/models", headers=self._headers(), allow_redirects=False, timeout=self._request_timeout(max(2, int(getattr(settings, "AI_MODEL_DISCOVERY_TIMEOUT_SECONDS", 6)))),
            )
        except requests.Timeout as exc:
            raise AIProviderError("OpenRouter request timed out.", category="timeout", retryable=True) from exc
        except requests.ConnectionError as exc:
            raise AIProviderError("OpenRouter connection failed.", category="network_error", retryable=True) from exc
        except requests.RequestException as exc:
            raise AIProviderError("OpenRouter request failed.", category="network_error", retryable=True) from exc
        if not response.ok:
            raise _provider_http_error(self.name, response)
        try:
            data = response.json()
        except ValueError as exc:
            raise AIResponseError("OpenRouter returned invalid JSON.") from exc
        entries = data.get("data") if isinstance(data, dict) else None
        if not isinstance(entries, list):
            raise AIResponseError("OpenRouter returned an invalid model list.")
        models, seen = [], set()
        for item in entries:
            model_id = str(item.get("id") or "").strip() if isinstance(item, dict) else ""
            if model_id and model_id not in seen:
                seen.add(model_id)
                models.append({"id": model_id, "name": str(item.get("name") or model_id), "capabilities": ["chat"]})
        return models




