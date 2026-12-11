from ai.services.context_provider import ContextProvider
from knowledge.models import KnowledgeItem


class KnowledgeContextProvider(ContextProvider):
    key = "knowledge"

    def get(self, *, user, purpose="chat", refs=None, limit=20, max_chars=1500):
        if not user or not getattr(user, "is_authenticated", False):
            return []
        qs = KnowledgeItem.objects.filter(user=user, is_archived=False)
        if refs:
            qs = qs.filter(pk__in=list(refs))
        return [{"id": x.pk, "title": x.title, "type": x.knowledge_type,
                 "content": (x.content or "")[:max_chars]}
                for x in qs.order_by("-updated_at")[:max(0, min(int(limit), 50))]]
