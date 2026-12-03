import json
import re

from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_date

from goals.models import Goal
from projects.models import Project, ProjectGoal, ProjectTask
from tasks.models import Task
from ideas.models import Idea


class IdeaService:
    @staticmethod
    def _append_history(idea, event, details=None):
        idea.add_history(event, details)
        idea.save(update_fields=["development_history", "updated_at"])

    @classmethod
    @transaction.atomic
    def convert_to_goal(cls, idea, user, payload=None):
        if idea.user_id != user.id:
            raise PermissionError("Idea does not belong to the current user.")
        if idea.status == Idea.Status.ARCHIVED:
            raise ValueError("Restore the idea before converting it to a goal.")
        if idea.goal_id:
            if idea.goal.user_id != user.id:
                raise PermissionError("Linked Goal does not belong to the current user.")
            return idea.goal, False

        payload = payload or {}
        if not isinstance(payload, dict):
            raise ValueError("Goal details must be an object.")
        title = (payload.get("title") or idea.title).strip()
        if not title:
            raise ValueError("Goal title is required.")
        category = payload.get("category", "personal")
        priority = payload.get("priority", idea.priority if idea.priority in Goal.Priority.values else "medium")
        if category not in Goal.Category.values:
            raise ValueError("Invalid goal category.")
        if priority not in Goal.Priority.values:
            raise ValueError("Invalid goal priority.")
        target_date = payload.get("target_date") or None
        if isinstance(target_date, str):
            target_date = parse_date(target_date)
            if target_date is None:
                raise ValueError("target_date must be a valid YYYY-MM-DD date.")
        goal = Goal.objects.create(
            user=user,
            title=title[:255],
            description=payload.get("description", idea.description) or "",
            category=category,
            priority=priority,
            status=Goal.Status.PLANNED,
            target_date=target_date,
            metadata={"source": "idea", "idea_id": idea.pk},
        )
        idea.goal = goal
        idea.status = Idea.Status.CONVERTED
        idea.converted_at = timezone.now()
        idea.add_history("converted_to_goal", {"goal_id": goal.pk})
        idea.save(update_fields=[
            "goal", "status", "converted_at", "development_history", "updated_at"
        ])
        return goal, True

    @classmethod
    @transaction.atomic
    def create_project_with_tasks(cls, idea, user, payload):
        if idea.user_id != user.id:
            raise PermissionError("Idea does not belong to the current user.")
        if idea.status == Idea.Status.ARCHIVED:
            raise ValueError("Restore the idea before creating a project.")
        if idea.project_id:
            if idea.project.user_id != user.id:
                raise PermissionError("Linked Project does not belong to the current user.")
            return idea.project, [], False
        if not idea.goal_id:
            raise ValueError("Convert this idea to a goal before creating a project.")
        payload = payload or {}
        if not isinstance(payload, dict):
            raise ValueError("Project details must be an object.")

        title = (payload.get("title") or idea.title).strip()
        if not title:
            raise ValueError("Project title is required.")
        task_payloads = payload.get("tasks") or []
        if not isinstance(task_payloads, list) or len(task_payloads) > 50:
            raise ValueError("Tasks must be a list containing no more than 50 items.")

        project = Project.objects.create(
            user=user,
            title=title[:255],
            description=payload.get("description", idea.description) or "",
            status=Project.Status.PLANNING,
            metadata={"source": "idea", "idea_id": idea.pk, "goal_id": idea.goal_id},
        )
        ProjectGoal.objects.get_or_create(project=project, goal=idea.goal)
        created_tasks = []
        for index, item in enumerate(task_payloads):
            if not isinstance(item, dict):
                raise ValueError(f"Task at position {index + 1} must be an object.")
            task_title = str(item.get("title") or "").strip()
            if not task_title:
                raise ValueError(f"Task at position {index + 1} requires a title.")
            priority = item.get("priority", Task.Priority.MEDIUM)
            if priority not in Task.Priority.values:
                raise ValueError(f"Invalid priority for task: {task_title}.")
            scheduled_date = item.get("scheduled_date") or timezone.localdate()
            if isinstance(scheduled_date, str):
                scheduled_date = parse_date(scheduled_date)
                if scheduled_date is None:
                    raise ValueError(f"Invalid scheduled_date for task: {task_title}.")
            estimated_minutes = int(item.get("estimated_minutes") or 0)
            if estimated_minutes < 0:
                raise ValueError(f"estimated_minutes cannot be negative for task: {task_title}.")
            task = Task.objects.create(
                user=user,
                goal=idea.goal,
                title=task_title[:255],
                description=str(item.get("description") or ""),
                priority=priority,
                scheduled_date=scheduled_date,
                estimated_minutes=estimated_minutes,
            )
            ProjectTask.objects.get_or_create(project=project, task=task)
            created_tasks.append(task)

        if created_tasks:
            from goals.services import GoalService
            GoalService.recalculate_from_tasks(idea.goal)

        idea.project = project
        idea.add_history("converted_to_project", {
            "project_id": project.pk,
            "task_ids": [task.pk for task in created_tasks],
        })
        idea.save(update_fields=["project", "development_history", "updated_at"])
        return project, created_tasks, True


    @classmethod
    @transaction.atomic
    def create_marketing_content(cls, idea, user, payload):
        if idea.user_id != user.id:
            raise PermissionError("Idea does not belong to the current user.")
        if idea.status == Idea.Status.ARCHIVED:
            raise ValueError("Restore the idea before creating Marketing content.")
        if not isinstance(payload, dict):
            raise ValueError("Content details must be an object.")
        from marketing.models import MarketingContent

        title = str(payload.get("title") or idea.title).strip()
        if not title:
            raise ValueError("Content title is required.")
        content_type = payload.get("content_type", MarketingContent.TYPE_POST)
        if content_type not in dict(MarketingContent.TYPE_CHOICES):
            raise ValueError("Invalid marketing content type.")

        project = idea.project
        if project is not None and project.user_id != user.id:
            raise PermissionError("Linked Project does not belong to the current user.")
        project_id = payload.get("project_id")
        if project_id:
            selected_project = Project.objects.filter(pk=project_id, user=user).first()
            if selected_project is None:
                raise PermissionError("Project does not belong to the current user.")
            if project is not None and selected_project.pk != project.pk:
                raise ValueError("Content must use the Project already linked to this Idea.")
            project = selected_project
            if idea.goal_id and not ProjectGoal.objects.filter(project=project, goal=idea.goal).exists():
                raise ValueError("The selected Project is not linked to this Idea's Goal.")

        content = MarketingContent.objects.create(
            user=user,
            idea=idea,
            project=project,
            title=title[:255],
            body=str(payload.get("body") or idea.description),
            content_type=content_type,
            status=MarketingContent.STATUS_DRAFT,
        )
        idea.add_history("marketing_content_created", {
            "content_id": content.pk,
            "project_id": project.pk if project else None,
        })
        idea.save(update_fields=["development_history", "updated_at"])
        return content

    @staticmethod
    def parse_ai_json(content):
        text = (content or "").strip()
        fenced = re.search(r"```(?:json)?\s*(.*?)```", text, flags=re.IGNORECASE | re.DOTALL)
        if fenced:
            text = fenced.group(1).strip()
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end <= start:
            raise ValueError("AI response did not contain a JSON object.")
        result = json.loads(text[start:end + 1])
        if not isinstance(result, dict):
            raise ValueError("AI response must be a JSON object.")
        return result
