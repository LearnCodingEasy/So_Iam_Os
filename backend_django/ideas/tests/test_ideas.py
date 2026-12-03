from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from goals.models import Goal
from ideas.models import Idea
from projects.models import Project, ProjectGoal, ProjectTask
from tasks.models import Task

User = get_user_model()


class IdeaApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="ideas-owner@example.test", password="safe-test-password", name="Ideas Owner"
        )
        self.other = User.objects.create_user(
            email="ideas-other@example.test", password="safe-test-password", name="Other"
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_create_and_list_ideas_are_user_scoped(self):
        response = self.client.post("/api/ideas/", {
            "title": "Build a personal knowledge product",
            "description": "Turn notes into useful products.",
            "tags": ["knowledge", "business"],
        }, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Idea.objects.filter(user=self.user).count(), 1)

        Idea.objects.create(user=self.other, title="Private idea")
        listing = self.client.get("/api/ideas/")
        self.assertEqual(listing.status_code, 200)
        results = listing.data.get("results", listing.data)
        self.assertEqual([row["title"] for row in results], ["Build a personal knowledge product"])

    def test_user_cannot_read_another_users_idea(self):
        foreign = Idea.objects.create(user=self.other, title="Private")
        response = self.client.get(f"/api/ideas/{foreign.pk}/")
        self.assertEqual(response.status_code, 404)

    def test_delete_archives_instead_of_destroying(self):
        idea = Idea.objects.create(user=self.user, title="Archive me")
        response = self.client.delete(f"/api/ideas/{idea.pk}/")
        self.assertEqual(response.status_code, 204)
        idea.refresh_from_db()
        self.assertEqual(idea.status, Idea.Status.ARCHIVED)
        self.assertIsNotNone(idea.archived_at)

    @patch("ideas.api.views.ideas_views.AIService.chat")
    def test_restoring_archived_converted_idea_preserves_conversion_state(self):
        goal = Goal.objects.create(user=self.user, title="Already converted")
        idea = Idea.objects.create(
            user=self.user,
            title="Converted idea",
            status=Idea.Status.CONVERTED,
            goal=goal,
        )
        archived = self.client.post(f"/api/ideas/{idea.pk}/archive/", {}, format="json")
        self.assertEqual(archived.status_code, 200)
        restored = self.client.post(f"/api/ideas/{idea.pk}/restore/", {}, format="json")
        self.assertEqual(restored.status_code, 200)
        idea.refresh_from_db()
        self.assertEqual(idea.status, Idea.Status.CONVERTED)
        self.assertEqual(idea.goal_id, goal.pk)

    def test_archived_idea_can_be_restored(self):
        idea = Idea.objects.create(user=self.user, title="Restore me", status=Idea.Status.ARCHIVED)
        response = self.client.post(f"/api/ideas/{idea.pk}/restore/", {}, format="json")
        self.assertEqual(response.status_code, 200)
        idea.refresh_from_db()
        self.assertEqual(idea.status, Idea.Status.DRAFT)
        self.assertIsNone(idea.archived_at)

    def test_ai_analysis_is_saved_as_unapproved_proposal(self, mock_chat):
        idea = Idea.objects.create(user=self.user, title="AI learning planner")
        mock_chat.return_value = {
            "assistant_message": SimpleNamespace(content='{"summary":"Useful","evaluation":{"value":4}}'),
            "provider": "ollama",
            "model": "test-model",
        }
        response = self.client.post(f"/api/ideas/{idea.pk}/analyze/", {}, format="json")
        self.assertEqual(response.status_code, 200)
        idea.refresh_from_db()
        self.assertEqual(idea.ai_proposal["summary"], "Useful")
        self.assertEqual(response.data["approved"], False)
        self.assertIsNone(idea.goal_id)

    def test_ai_proposal_requires_explicit_confirmation(self):
        idea = Idea.objects.create(user=self.user, title="Proposal")
        idea.ai_proposal = {"proposed_fields": {"title": "Suggested title"}}
        idea.save(update_fields=["ai_proposal"])
        response = self.client.post(
            f"/api/ideas/{idea.pk}/approve-proposal/",
            {"fields": ["title"]}, format="json"
        )
        self.assertEqual(response.status_code, 400)
        idea.refresh_from_db()
        self.assertEqual(idea.title, "Proposal")

    def test_conversion_to_goal_is_confirmed_and_idempotent(self):
        idea = Idea.objects.create(user=self.user, title="Launch a learning service")
        denied = self.client.post(
            f"/api/ideas/{idea.pk}/convert-to-goal/", {}, format="json"
        )
        self.assertEqual(denied.status_code, 400)
        created = self.client.post(
            f"/api/ideas/{idea.pk}/convert-to-goal/",
            {"confirm": True}, format="json"
        )
        self.assertEqual(created.status_code, 201)
        goal_id = created.data["goal"]["id"]
        repeated = self.client.post(
            f"/api/ideas/{idea.pk}/convert-to-goal/",
            {"confirm": True}, format="json"
        )
        self.assertEqual(repeated.status_code, 200)
        self.assertEqual(repeated.data["goal"]["id"], goal_id)
        self.assertEqual(Goal.objects.filter(user=self.user).count(), 1)

    def test_idea_can_create_draft_marketing_content_with_provenance(self):
        from marketing.models import MarketingContent

        idea = Idea.objects.create(user=self.user, title="Publish a learning guide", description="A practical guide.")
        response = self.client.post(
            f"/api/ideas/{idea.pk}/create-content/",
            {"confirm": True, "content": {"content_type": "post"}},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        content = MarketingContent.objects.get(pk=response.data["content"]["id"])
        self.assertEqual(content.user, self.user)
        self.assertEqual(content.idea, idea)
        self.assertIsNone(content.project)
        self.assertEqual(content.status, MarketingContent.STATUS_DRAFT)

    def test_project_conversion_creates_goal_link_and_user_tasks(self):
        idea = Idea.objects.create(user=self.user, title="Create a learning platform")
        goal_response = self.client.post(
            f"/api/ideas/{idea.pk}/convert-to-goal/",
            {"confirm": True}, format="json"
        )
        self.assertEqual(goal_response.status_code, 201)
        response = self.client.post(
            f"/api/ideas/{idea.pk}/create-project/",
            {
                "confirm": True,
                "project": {
                    "tasks": [
                        {"title": "Research audience", "priority": "high", "estimated_minutes": 60},
                        {"title": "Create first prototype"},
                    ]
                },
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        project = Project.objects.get(pk=response.data["project"]["id"], user=self.user)
        self.assertTrue(ProjectGoal.objects.filter(project=project, goal_id=goal_response.data["goal"]["id"]).exists())
        self.assertEqual(ProjectTask.objects.filter(project=project).count(), 2)
        self.assertEqual(Task.objects.filter(user=self.user, goal_id=project.goals.first().goal_id).count(), 2)
