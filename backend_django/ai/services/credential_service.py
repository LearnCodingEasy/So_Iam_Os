from django.utils import timezone
from ..models import AIProviderCredential
from ..providers import get_ai_provider

class CredentialService:
    def __init__(self,user): self.user=user
    def save(self,provider,api_key,metadata=None):
        obj,_=AIProviderCredential.objects.get_or_create(user=self.user,provider=provider)
        obj.set_api_key(api_key); obj.metadata=metadata or {}; obj.status='needs_review'; obj.save()
        return obj
    def validate(self,provider,model=''):
        obj=AIProviderCredential.objects.filter(user=self.user,provider=provider).first()
        if not obj or not obj.has_api_key: return {'valid':False,'status':'needs_review','error':'Credential is missing.'}
        try:
            result = get_ai_provider(provider, user=self.user).health_check()
            valid = bool(result.get("healthy"))
            # A reachable-but-unhealthy endpoint or an inconclusive probe does
            # not prove that the saved credential is invalid.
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
