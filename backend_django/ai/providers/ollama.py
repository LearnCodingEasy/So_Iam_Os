import requests
from django.conf import settings
from ..exceptions import AIConfigurationError, AIError, AIProviderError, AIResponseError
from .base import BaseAIProvider, _provider_http_error

class OllamaProvider(BaseAIProvider):
    name = "ollama"

    def __init__(self, user=None):
        super().__init__(user)
        self.base_url = self._validated_base_url(getattr(settings, "OLLAMA_BASE_URL", "http://127.0.0.1:11434"))
        self.default_model = str(self._configured_value("model", getattr(settings, "OLLAMA_MODEL", "gemma3:4b"))).strip()
        self.auth_token = str(self._configured_value("auth_token", "")).strip()


    def generate(self, messages, model=None, temperature=None, max_tokens=None, timeout_seconds=None):
        selected_model = model or self.default_model
        payload = {"model": selected_model,
                   "messages": messages, "stream": False}
        options = {}
        if temperature is not None:
            options["temperature"] = temperature
        if max_tokens is not None:
            options["num_predict"] = max_tokens
        if options:
            payload["options"] = options
        headers = {"Authorization": f"Bearer {self.auth_token}"} if self.auth_token else {}
        try:
            response = requests.post(
                f"{self.base_url.rstrip('/')}/api/chat", json=payload, headers=headers, timeout=self._request_timeout(timeout_seconds), allow_redirects=False)
        except requests.Timeout as exc:
            raise AIProviderError("Ollama request timed out.", category="timeout", retryable=True) from exc
        except requests.ConnectionError as exc:
            raise AIProviderError("Ollama connection failed.", category="network_error", retryable=True) from exc
        except requests.RequestException as exc:
            raise AIProviderError("Ollama connection failed.", category="network_error", retryable=True) from exc
        if not response.ok:
            raise _provider_http_error(self.name, response)
        try:
            data = response.json()
        except ValueError as exc:
            raise AIResponseError("Ollama returned invalid JSON.") from exc
        content = data.get("message", {}).get("content", "").strip()
        if not content:
            raise AIResponseError("Ollama returned an empty response.")
        return {"content": content, "provider": self.name, "model": selected_model, **self.normalize_usage(data, self.name), "raw": data}

    def generate_stream(self, messages, model=None, temperature=None, max_tokens=None, timeout_seconds=None):
        import json

        selected_model = model or self.default_model
        payload = {"model": selected_model, "messages": messages, "stream": True}
        options = {}
        if temperature is not None:
            options["temperature"] = temperature
        if max_tokens is not None:
            options["num_predict"] = max_tokens
        if options:
            payload["options"] = options
        headers = {"Authorization": f"Bearer {self.auth_token}"} if self.auth_token else {}
        try:
            response = requests.post(
                f"{self.base_url.rstrip('/')}/api/chat",
                json=payload,
                headers=headers,
                stream=True,
                timeout=self._request_timeout(timeout_seconds),
                allow_redirects=False,
            )
        except requests.Timeout as exc:
            raise AIProviderError("Ollama request timed out.", category="timeout", retryable=True) from exc
        except requests.RequestException as exc:
            raise AIProviderError("Ollama connection failed.", category="network_error", retryable=True) from exc
        if not response.ok:
            raise _provider_http_error(self.name, response)
        try:
            for line in response.iter_lines(decode_unicode=True):
                if not line:
                    continue
                try:
                    data = json.loads(line)
                except (TypeError, ValueError):
                    continue
                delta = ((data.get("message") or {}).get("content") or "")
                if delta:
                    yield {"delta": delta, "content": delta, "provider": self.name,
                           "model": selected_model, "done": False}
                if data.get("done"):
                    yield {"delta": "", "content": "", "provider": self.name,
                           "model": selected_model, "done": True}
                    break
        finally:
            response.close()


    def health_check(self):
        try:
            models = self.list_models()
            return {
                "healthy": bool(models),
                "service_reachable": True,
                "models_installed": len(models),
                "provider": self.name,
                "error_code": None if models else "no_models_installed",
            }
        except AIError as exc:
            return {
                "healthy": False,
                "service_reachable": False,
                "models_installed": 0,
                "provider": self.name,
                "error_code": exc.category,
                "retryable": exc.retryable,
                "provider_status": getattr(exc, "status_code", None),
            }

    def list_models(self):
        try:
            response = requests.get(
                f"{self.base_url.rstrip('/')}/api/tags", allow_redirects=False, timeout=self._request_timeout(max(2, int(getattr(settings, "AI_MODEL_DISCOVERY_TIMEOUT_SECONDS", 6)))))
        except requests.Timeout as exc:
            raise AIProviderError("Ollama model discovery timed out.", category="timeout", retryable=True) from exc
        except requests.ConnectionError as exc:
            raise AIProviderError("Ollama model discovery failed.", category="network_error", retryable=True) from exc
        except requests.RequestException as exc:
            raise AIProviderError("Ollama model discovery failed.", category="network_error", retryable=True) from exc
        if not response.ok:
            raise _provider_http_error(self.name, response)
        try:
            data = response.json()
        except ValueError as exc:
            raise AIResponseError("Ollama returned invalid JSON.") from exc
        entries = data.get("models") if isinstance(data, dict) else None
        if not isinstance(entries, list):
            raise AIResponseError("Ollama returned an invalid model list.")
        models, seen = [], set()
        for item in entries:
            model_id = str(item.get("name") or "").strip() if isinstance(item, dict) else ""
            if model_id and model_id not in seen:
                seen.add(model_id)
                models.append({"id": model_id, "name": model_id, "capabilities": ["chat"]})
        return models



