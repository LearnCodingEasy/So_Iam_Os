from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from projects.models import Project, ProjectMember, ProjectContext, ProjectGoal, ProjectTask
from goals.models import Goal
from tasks.models import Task
from tasks.api.serializers import TaskSerializer
from projects.api.serializers import ProjectSerializer, ProjectMemberSerializer, ProjectContextSerializer


class ProjectViewSet(viewsets.ModelViewSet):
    permission_classes=[IsAuthenticated]; serializer_class=ProjectSerializer
    def get_queryset(self): return Project.objects.filter(user=self.request.user).prefetch_related('members')
    def perform_create(self,s): s.save(user=self.request.user)
    @action(detail=True,methods=['get','put','patch'])
    def context(self,request,pk=None):
        project=self.get_object(); obj,_=ProjectContext.objects.get_or_create(project=project)
        if request.method=='GET': return Response(ProjectContextSerializer(obj).data)
        ser=ProjectContextSerializer(obj,data=request.data,partial=True); ser.is_valid(raise_exception=True); ser.save(); return Response(ser.data)

    @action(detail=True, methods=["get", "post"], url_path="tasks")
    def tasks(self, request, pk=None):
        project = self.get_object()
        if request.method == "GET":
            queryset = Task.objects.filter(
                user=request.user, project_links__project=project
            ).distinct()
            return Response(TaskSerializer(queryset, many=True, context={"request": request}).data)

        task_ids = request.data.get("task_ids") or []
        if (not isinstance(task_ids, list) or len(task_ids) > 100
                or any(not isinstance(item, int) or isinstance(item, bool) for item in task_ids)):
            return Response({"detail": "task_ids must be a list of at most 100 integer IDs."}, status=status.HTTP_400_BAD_REQUEST)
        tasks = Task.objects.filter(user=request.user, pk__in=task_ids)
        if tasks.count() != len(set(task_ids)):
            return Response({"detail": "One or more tasks do not exist or are not owned by this user."}, status=status.HTTP_400_BAD_REQUEST)
        for task in tasks:
            ProjectTask.objects.get_or_create(project=project, task=task)
        return Response(TaskSerializer(tasks, many=True, context={"request": request}).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["get", "post"], url_path="goals")
    def goals(self, request, pk=None):
        project = self.get_object()
        if request.method == "GET":
            links = ProjectGoal.objects.filter(project=project, goal__user=request.user).select_related("goal")
            return Response([{"id": link.goal_id, "title": link.goal.title, "status": link.goal.status} for link in links])

        goal_ids = request.data.get("goal_ids") or []
        if (not isinstance(goal_ids, list) or len(goal_ids) > 100
                or any(not isinstance(item, int) or isinstance(item, bool) for item in goal_ids)):
            return Response({"detail": "goal_ids must be a list of at most 100 integer IDs."}, status=status.HTTP_400_BAD_REQUEST)
        goals = Goal.objects.filter(user=request.user, pk__in=goal_ids)
        if goals.count() != len(set(goal_ids)):
            return Response({"detail": "One or more goals do not exist or are not owned by this user."}, status=status.HTTP_400_BAD_REQUEST)
        for goal in goals:
            ProjectGoal.objects.get_or_create(project=project, goal=goal)
        return Response([{"id": goal.pk, "title": goal.title, "status": goal.status} for goal in goals], status=status.HTTP_200_OK)


class ProjectMemberViewSet(viewsets.ModelViewSet):
    permission_classes=[IsAuthenticated]; serializer_class=ProjectMemberSerializer
    def get_queryset(self): return ProjectMember.objects.filter(project__user=self.request.user)


class ProjectContextViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes=[IsAuthenticated]; serializer_class=ProjectContextSerializer
    def get_queryset(self): return ProjectContext.objects.filter(project__user=self.request.user)
