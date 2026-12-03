from django.test import TestCase

# Create your tests here.


from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from goals.models import Goal
from projects.models import Project, ProjectGoal, ProjectTask
from tasks.models import Task


class ProjectRelationshipApiTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            email="project-owner@example.test", password="safe-test-password", name="Project Owner"
        )
        self.other = User.objects.create_user(
            email="project-other@example.test", password="safe-test-password", name="Other"
        )
        self.project = Project.objects.create(user=self.user, title="Project")
        self.task = Task.objects.create(user=self.user, title="Owned task")
        self.foreign_task = Task.objects.create(user=self.other, title="Foreign task")
        self.goal = Goal.objects.create(user=self.user, title="Owned goal")
        self.foreign_goal = Goal.objects.create(user=self.other, title="Foreign goal")
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_project_can_list_and_link_owned_tasks(self):
        response = self.client.post(
            f"/api/projects/projects/{self.project.pk}/tasks/",
            {"task_ids": [self.task.pk]}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(ProjectTask.objects.filter(project=self.project, task=self.task).exists())
        listing = self.client.get(f"/api/projects/projects/{self.project.pk}/tasks/")
        self.assertEqual(listing.status_code, 200)
        self.assertEqual([row["id"] for row in listing.data], [self.task.pk])

    def test_project_cannot_link_foreign_tasks(self):
        response = self.client.post(
            f"/api/projects/projects/{self.project.pk}/tasks/",
            {"task_ids": [self.foreign_task.pk]}, format="json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(ProjectTask.objects.filter(project=self.project, task=self.foreign_task).exists())

    def test_project_can_link_only_owned_goals(self):
        response = self.client.post(
            f"/api/projects/projects/{self.project.pk}/goals/",
            {"goal_ids": [self.goal.pk]}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(ProjectGoal.objects.filter(project=self.project, goal=self.goal).exists())
        denied = self.client.post(
            f"/api/projects/projects/{self.project.pk}/goals/",
            {"goal_ids": [self.foreign_goal.pk]}, format="json"
        )
        self.assertEqual(denied.status_code, 400)
