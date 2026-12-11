from ai.services.context_provider import ContextProvider
from projects.models import Project


class ProjectContextProvider(ContextProvider):
    key = "projects"

    def get(self, *, user, purpose="project_planning", refs=None, limit=10, max_chars=500):
        if not user or not getattr(user, "is_authenticated", False):
            return []
        qs = Project.objects.filter(user=user)
        if refs:
            qs = qs.filter(pk__in=list(refs))
        return [{"id": x.pk, "title": x.title, "status": x.status,
                 "description": (x.description or "")[:max_chars]}
                for x in qs.order_by("-updated_at")[:max(0, min(int(limit), 50))]]
