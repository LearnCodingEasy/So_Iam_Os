from django.db import IntegrityError
from rest_framework.exceptions import ValidationError
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter
from rest_framework.response import Response

from core.api.owned import OwnedModelViewSet
from social.api.serializers import SocialCategorySerializer, SocialPersonSerializer
from social.models import SocialCategory, SocialPerson
from social.services import people as people_service


class SocialPersonViewSet(OwnedModelViewSet):
    """CRUD for the signed-in user's saved external people (never other users')."""

    queryset_model = SocialPerson
    serializer_class = SocialPersonSerializer
    select_related = ("category",)
    filter_backends = [OrderingFilter]
    ordering_fields = ["name", "created_at", "updated_at"]
    ordering = ["name", "id"]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "list":
            return people_service.filter_people(queryset, self.request.query_params)
        return queryset

    def perform_create(self, serializer):
        try:
            super().perform_create(serializer)
        except IntegrityError:
            raise ValidationError({"profile_url": "You already saved a person with this link."})

    def destroy(self, request, *args, **kwargs):
        person = self.get_object()
        if person.archived_at is None:
            return Response(
                {"detail": "Archive this person before deleting permanently."},
                status=status.HTTP_409_CONFLICT,
            )
        person.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"])
    def archive(self, request, pk=None):
        person = people_service.archive_person(self.get_object())
        return Response(self.get_serializer(person).data)

    @action(detail=True, methods=["post"])
    def restore(self, request, pk=None):
        person = self.get_object()
        try:
            people_service.restore_person(person)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_409_CONFLICT)
        return Response(self.get_serializer(person).data)

    @action(detail=False, methods=["get"])
    def facets(self, request):
        return Response(people_service.people_facets(request.user))


class SocialCategoryViewSet(OwnedModelViewSet):
    """Sections (categories). No DELETE: sections are archived via ``POST .../archive/``."""

    queryset_model = SocialCategory
    serializer_class = SocialCategorySerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ["name", "created_at"]
    ordering = ["name", "id"]
    http_method_names = ["get", "post", "put", "patch", "head", "options"]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "list" and self.request.query_params.get("archived") != "include":
            queryset = queryset.filter(archived_at__isnull=True)
        elif self.action in {"update", "partial_update"}:
            queryset = queryset.filter(archived_at__isnull=True)
        return people_service.categories_with_counts(queryset)

    @action(detail=True, methods=["post"])
    def archive(self, request, pk=None):
        category = self.get_object()
        moved = people_service.archive_category(category)
        data = self.get_serializer(category).data
        data["people_unassigned"] = moved
        return Response(data)
