from unittest.mock import Mock, patch

from django.test import SimpleTestCase, override_settings

from ai.providers.openai import OpenAIProvider


class OpenAIProviderAdapterTests(SimpleTestCase):
    @override_settings(OPENAI_API_KEY="test-key", OPENAI_BASE_URL="https://api.openai.com/v1")
    @patch("ai.providers.openai.requests.post")
    def test_reasoning_models_use_max_completion_tokens_without_temperature(self, mock_post):
        response = Mock()
        response.ok = True
        response.json.return_value = {
            "choices": [{"message": {"content": "OK"}}]
        }
        mock_post.return_value = response

        provider = OpenAIProvider()
        provider.generate(
            messages=[{"role": "user", "content": "Hello"}],
            model="gpt-5.1",
            temperature=0.4,
            max_tokens=20,
            timeout_seconds=5,
        )

        payload = mock_post.call_args.kwargs["json"]
        self.assertEqual(payload["max_completion_tokens"], 20)
        self.assertNotIn("max_tokens", payload)
        self.assertNotIn("temperature", payload)

    @override_settings(OPENAI_API_KEY="test-key", OPENAI_BASE_URL="https://api.openai.com/v1")
    @patch("ai.providers.openai.requests.post")
    def test_standard_models_keep_max_tokens_and_temperature(self, mock_post):
        response = Mock()
        response.ok = True
        response.json.return_value = {
            "choices": [{"message": {"content": "OK"}}]
        }
        mock_post.return_value = response

        provider = OpenAIProvider()
        provider.generate(
            messages=[{"role": "user", "content": "Hello"}],
            model="gpt-4o-mini",
            temperature=0.3,
            max_tokens=20,
            timeout_seconds=5,
        )

        payload = mock_post.call_args.kwargs["json"]
        self.assertEqual(payload["max_tokens"], 20)
        self.assertEqual(payload["temperature"], 0.3)


class ProviderErrorNormalizationTests(SimpleTestCase):
    def test_upstream_auth_error_keeps_safe_provider_code(self):
        from ai.providers.base import _provider_http_error

        response = Mock()
        response.status_code = 401
        response.headers = {}
        response.json.return_value = {
            "error": {"code": "invalid_api_key", "message": "secret detail must not leak"}
        }
        error = _provider_http_error("openai", response)

        self.assertEqual(error.category, "authentication")
        self.assertEqual(error.provider_code, "invalid_api_key")
        self.assertNotIn("secret detail", str(error))


class NonStreamingTimeoutPropagationTests(SimpleTestCase):
    @override_settings(
        AI_PROVIDER_TIMEOUT_SECONDS=35,
        AI_TOTAL_DEADLINE_SECONDS=100,
        AI_MAX_PROVIDER_ATTEMPTS=1,
        AI_MAX_RETRIES_PER_PROVIDER=0,
    )
    @patch("ai.providers.get_ai_provider")
    def test_chat_uses_user_configured_provider_timeout(self, get_provider):
        from ai.services.core import AIFallbackChainService

        get_provider.return_value.generate.return_value = {
            "content": "OK", "provider": "ollama", "model": "gemma3:4b"
        }
        AIFallbackChainService.generate_completion(
            messages=[{"role": "user", "content": "hello"}],
            preferred_provider="ollama",
            fallback_enabled=False,
            timeout_seconds=75,
        )
        self.assertEqual(
            get_provider.return_value.generate.call_args.kwargs["timeout_seconds"],
            75,
        )


class ProviderTimeoutAndDiscoveryTests(SimpleTestCase):
    @override_settings(AI_PROVIDER_CONNECT_TIMEOUT_SECONDS=3, AI_PROVIDER_READ_TIMEOUT_SECONDS=41)
    def test_connect_and_read_timeouts_are_configured_separately(self):
        provider = OpenAIProvider.__new__(OpenAIProvider)
        from ai.providers.base import BaseAIProvider
        self.assertEqual(BaseAIProvider._request_timeout(provider), (3, 41))
        self.assertEqual(BaseAIProvider._request_timeout(provider, 12), (3, 12))

    @override_settings(OPENAI_API_KEY="test-key", OPENAI_BASE_URL="https://api.openai.com/v1")
    @patch("ai.providers.openai.requests.get")
    def test_malformed_model_discovery_response_is_normalized(self, mock_get):
        from ai.exceptions import AIResponseError
        response = Mock(ok=True)
        response.json.return_value = {"data": {"not": "a-list"}}
        mock_get.return_value = response
        with self.assertRaises(AIResponseError):
            OpenAIProvider().list_models()
        self.assertFalse(mock_get.call_args.kwargs.get("allow_redirects", True))


class OpenAICredentialResolutionTests(SimpleTestCase):
    def test_user_credential_takes_precedence_over_environment_key(self):
        from types import SimpleNamespace
        from ai.providers.openai import OpenAIProvider
        credential = SimpleNamespace(
            has_api_key=True,
            metadata={},
            get_api_key=lambda: "user-scoped-key",
            save=Mock(),
        )
        user = SimpleNamespace(pk=17, is_authenticated=True)
        with override_settings(OPENAI_API_KEY="environment-key"):
            with patch("ai.providers.base.AIProviderCredential.objects.filter") as query:
                query.return_value.first.return_value = credential
                provider = OpenAIProvider(user=user)
        self.assertEqual(provider.api_key, "user-scoped-key")

    @override_settings(OPENAI_API_KEY="environment-key")
    def test_environment_key_is_used_when_user_credential_is_missing(self):
        from types import SimpleNamespace
        user = SimpleNamespace(pk=18, is_authenticated=True)
        with patch("ai.providers.base.AIProviderCredential.objects.filter") as query:
            query.return_value.first.return_value = None
            provider = OpenAIProvider(user=user)
        self.assertEqual(provider.api_key, "environment-key")

    @override_settings(OPENAI_API_KEY="test-key", OPENAI_BASE_URL="https://api.openai.com/v1")
    @patch("ai.providers.openai.requests.post")
    def test_generation_uses_bearer_auth_and_disables_redirects(self, mock_post):
        response = Mock(ok=True)
        response.json.return_value = {"choices": [{"message": {"content": "OK"}}]}
        mock_post.return_value = response
        OpenAIProvider().generate([{"role": "user", "content": "hello"}], model="gpt-4o-mini")
        kwargs = mock_post.call_args.kwargs
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer test-key")
        self.assertFalse(kwargs["allow_redirects"])
