from ai.services.context_provider import ContextProvider
from memory.models import MemoryItem


class MemoryContextProvider(ContextProvider):
    key = "memory"

    def get(self, *, user, purpose="memory_recall", refs=None, limit=20, max_chars=1000):
        if not user or not getattr(user, "is_authenticated", False):
            return []
        qs = MemoryItem.objects.filter(user=user, is_active=True)
        if refs:
            qs = qs.filter(pk__in=list(refs))
        return [{"id": x.pk, "type": x.type, "key": x.key,
                 "content": (x.content or "")[:max_chars], "importance": x.importance}
                for x in qs.order_by("-importance", "-updated_at")[:max(0, min(int(limit), 50))]]
