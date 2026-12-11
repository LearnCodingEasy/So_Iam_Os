import logging

from django.db.models import Q
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ai.exceptions import AIError
from ai.services import AIService
from ideas.api.serializers import IdeaSerializer
from ideas.models import Idea
from ideas.services import IdeaService

logger = logging.getLogger(__name__)


class IdeaViewSet(viewsets.ModelViewSet):
    serializer_class = IdeaSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Idea.objects.filter(user=self.request.user).select_related("goal", "project")
        params = self.request.query_params
        if params.get("status"):
            queryset = queryset.filter(status=params["status"])
        if params.get("priority"):
            queryset = queryset.filter(priority=params["priority"])
        if params.get("category"):
            queryset = queryset.filter(category=params["category"])
        search = (params.get("search") or "").strip()
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(description__icontains=search)
                | Q(notes__icontains=search)
            )
        if self.action == "list" and params.get("include_archived") not in {"true", "1"}:
            queryset = queryset.exclude(status=Idea.Status.ARCHIVED)
        return queryset

    def perform_create(self, serializer):
        idea = serializer.save(user=self.request.user)
        idea.add_history("created", {})
        idea.save(update_fields=["development_history", "updated_at"])

    def perform_update(self, serializer):
        idea = serializer.save()
        idea.add_history("updated", {"fields": sorted(serializer.validated_data.keys())})
        idea.save(update_fields=["development_history", "updated_at"])

    def perform_destroy(self, instance):
        # Keep the operation safe: archive instead of hard-delete so provenance survives.
        if instance.status != Idea.Status.ARCHIVED:
            previous_status = instance.status
            instance.status = Idea.Status.ARCHIVED
            instance.archived_at = timezone.now()
            instance.add_history("archived", {
                "reason": "delete_requested",
                "previous_status": previous_status,
            })
            instance.save(update_fields=["status", "archived_at", "development_history", "updated_at"])

    @action(detail=True, methods=["post"])
    def archive(self, request, pk=None):
        idea = self.get_object()
        if idea.status != Idea.Status.ARCHIVED:
            previous_status = idea.status
            idea.status = Idea.Status.ARCHIVED
            idea.archived_at = timezone.now()
            idea.add_history("archived", {"previous_status": previous_status})
            idea.save(update_fields=["status", "archived_at", "development_history", "updated_at"])
        return Response(self.get_serializer(idea).data)

    @action(detail=True, methods=["post"])
    def restore(self, request, pk=None):
        idea = self.get_object()
        if idea.status == Idea.Status.ARCHIVED:
            previous_status = next(
                (
                    item.get("details", {}).get("previous_status")
                    for item in reversed(idea.development_history or [])
                    if item.get("event") == "archived"
                ),
                Idea.Status.DRAFT,
            )
            if previous_status not in Idea.Status.values or previous_status == Idea.Status.ARCHIVED:
                previous_status = Idea.Status.DRAFT
            idea.status = previous_status
            idea.archived_at = None
            idea.add_history("restored", {"status": previous_status})
            idea.save(update_fields=["status", "archived_at", "development_history", "updated_at"])
        return Response(self.get_serializer(idea).data)

    @action(detail=True, methods=["post"])
    def analyze(self, request, pk=None):
        idea = self.get_object()
        if idea.status == Idea.Status.ARCHIVED:
            raise ValidationError({"detail": "Restore the idea before requesting AI analysis."})
        message = (
            "Analyze the following idea using only the current user's authorized project context. "
            "Return ONLY valid JSON with keys: summary, evaluation, proposed_fields, opportunities, "
            "risks, required_knowledge, missing_skills, goal_suggestion, project_plan, tasks. "
            "evaluation must contain integer scores from 1 to 5 for value, feasibility, cost, "
            "required_skills, resources, difficulty, risks, potential_benefits, business_potential. "
            "proposed_fields may contain title, description, category, priority. "
            "Do not invent facts; label assumptions. This is a proposal only: do not create or "
            "change any records.\\n\\n"
            f"Idea title: {idea.title}\\nDescription: {idea.description}\\n"
            f"Category: {idea.category}\\nNotes: {idea.notes}\\nTags: {idea.tags}\\n"
        )
        try:
            result = AIService(request.user).chat(
                message=message,
                temperature=0.2,
                max_tokens=1600,
                idempotency_key=f"idea-analysis-{idea.pk}-{idea.updated_at.timestamp()}",
                task_type="idea_analysis",
                metadata={"source_app": "ideas", "source_action": "analysis_proposal"},
            )
            proposal = IdeaService.parse_ai_json(result["assistant_message"].content)
        except AIError as exc:
            return Response({
                "success": False,
                "error": str(exc),
                "error_code": getattr(exc, "category", "ai_error"),
            }, status=status.HTTP_502_BAD_GATEWAY)
        except (ValueError, KeyError, TypeError) as exc:
            logger.warning("Idea AI proposal could not be parsed for idea=%s: %s", idea.pk, exc)
            return Response({
                "success": False,
                "error": "The AI response could not be parsed as a structured proposal.",
            }, status=status.HTTP_502_BAD_GATEWAY)

        idea.ai_proposal = proposal
        idea.add_history("ai_analysis_proposed", {
            "provider": result.get("provider", ""),
            "model": result.get("model", ""),
        })
        idea.save(update_fields=["ai_proposal", "development_history", "updated_at"])
        return Response({
            "success": True,
            "proposal": proposal,
            "provider": result.get("provider"),
            "model": result.get("model"),
            "approved": False,
        })

    @action(detail=True, methods=["post"], url_path="approve-proposal")
    def approve_proposal(self, request, pk=None):
        idea = self.get_object()
        if idea.status == Idea.Status.ARCHIVED:
            raise ValidationError({"detail": "Restore the idea before approving a proposal."})
        if request.data.get("confirm") is not True:
            raise ValidationError({"confirm": "Explicit confirmation is required."})
        proposal = idea.ai_proposal or {}
        fields = request.data.get("fields") or ["title", "description", "category", "priority"]
        if not isinstance(fields, list):
            raise ValidationError({"fields": "Fields must be a list."})
        allowed = {"title", "description", "category", "priority", "evaluation"}
        proposed = proposal.get("proposed_fields") or {}
        changes = {}
        for field in fields:
            if field not in allowed:
                raise ValidationError({"fields": f"Unsupported field: {field}."})
            if field in proposed:
                changes[field] = proposed[field]
        serializer = self.get_serializer(idea, data=changes, partial=True)
        serializer.is_valid(raise_exception=True)
        idea = serializer.save()
        idea.add_history("ai_proposal_approved", {"fields": sorted(changes)})
        idea.save(update_fields=["development_history", "updated_at"])
        return Response({"approved": True, "idea": self.get_serializer(idea).data})

    @action(detail=True, methods=["post"], url_path="convert-to-goal")
    def convert_to_goal(self, request, pk=None):
        idea = self.get_object()
        if request.data.get("confirm") is not True:
            raise ValidationError({"confirm": "Explicit confirmation is required."})
        try:
            goal, created = IdeaService.convert_to_goal(idea, request.user, request.data.get("goal") or {})
        except (ValueError, PermissionError) as exc:
            raise ValidationError({"detail": str(exc)})
        return Response({
            "created": created,
            "goal": {"id": goal.pk, "title": goal.title, "status": goal.status},
            "idea": self.get_serializer(idea).data,
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="create-content")
    def create_content(self, request, pk=None):
        idea = self.get_object()
        if request.data.get("confirm") is not True:
            raise ValidationError({"confirm": "Explicit confirmation is required."})
        try:
            content = IdeaService.create_marketing_content(
                idea, request.user, request.data.get("content") or {}
            )
        except (ValueError, PermissionError, TypeError) as exc:
            raise ValidationError({"detail": str(exc)})
        return Response({
            "created": True,
            "content": {
                "id": content.pk,
                "title": content.title,
                "status": content.status,
                "idea": idea.pk,
                "project": content.project_id,
            },
            "idea": self.get_serializer(idea).data,
        }, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="create-project")
    def create_project(self, request, pk=None):
        idea = self.get_object()
        if request.data.get("confirm") is not True:
            raise ValidationError({"confirm": "Explicit confirmation is required."})
        try:
            project, tasks, created = IdeaService.create_project_with_tasks(
                idea, request.user, request.data.get("project") or {}
            )
        except (ValueError, PermissionError, TypeError) as exc:
            raise ValidationError({"detail": str(exc)})
        return Response({
            "created": created,
            "project": {"id": project.pk, "title": project.title, "status": project.status},
            "tasks": [{"id": task.pk, "title": task.title, "status": task.status} for task in tasks],
            "idea": self.get_serializer(idea).data,
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
