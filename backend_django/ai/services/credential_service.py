from django.utils import timezone
from ..models import AIProviderCredential
from ..providers import get_ai_provider


class CredentialService:
    def __init__(self, user):
        self.user = user

    def save(self, provider, api_key=None, metadata=None):
        """Partially upsert one user's provider credential without data loss."""
        obj, created = AIProviderCredential.objects.get_or_create(
            user=self.user, provider=provider
        )
        changed_fields = []
        if isinstance(metadata, dict) and metadata:
            obj.metadata = {**(obj.metadata or {}), **metadata}
            changed_fields.append("metadata")
        if api_key is not None and str(api_key).strip():
            obj.set_api_key(str(api_key).strip())
            obj.status = "needs_review"
            changed_fields.extend(["encrypted_api_key", "status"])
        if changed_fields:
            obj.save(update_fields=[*changed_fields, "updated_at"])
        return obj

    def validate(self, provider, model=""):
        obj = AIProviderCredential.objects.filter(user=self.user, provider=provider).first()
        if not obj or not obj.has_api_key:
            return {"valid": False, "status": "needs_review", "error": "Credential is missing."}
        try:
            result = get_ai_provider(provider, user=self.user).health_check()
            valid = bool(result.get("healthy"))
            credential_status = "valid" if valid else "needs_review"
        except Exception as exc:
            valid = False
            category = getattr(exc, "category", "provider_error")
            credential_status = "invalid" if category == "authentication" else "needs_review"
            result = {
                "healthy": False,
                "error_code": category,
                "retryable": bool(getattr(exc, "retryable", False)),
            }
        obj.status = credential_status
        obj.last_validated_at = timezone.now()
        obj.save(update_fields=["status", "last_validated_at", "updated_at"])
        return {"valid": valid, "status": obj.status, "provider": provider, "details": result}
