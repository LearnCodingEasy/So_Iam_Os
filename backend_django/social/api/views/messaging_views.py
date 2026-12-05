import uuid

from django.contrib.auth import get_user_model
from django.db.models import F, Max
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from social.api.serializers.messaging_serializers import (
    MessageSerializer,
    SendMessageSerializer,
    conversation_payload,
)
from social.models import ConversationParticipant, Message
from social.services import messaging as svc

User = get_user_model()
UUID_RE = "[0-9a-fA-F-]{36}"


def _int_param(request, name):
    raw = request.query_params.get(name)
    if raw in (None, ""):
        return None
    try:
        value = int(raw)
    except ValueError:
        raise ValueError(f"'{name}' must be a whole number.")
    if value < 0:
        raise ValueError(f"'{name}' must not be negative.")
    return value


def _fail(exc):
    if isinstance(exc, svc.MessagingNotFound):
        return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)
    if isinstance(exc, svc.MessagingForbidden):
        return Response({"detail": str(exc)}, status=status.HTTP_403_FORBIDDEN)
    return Response({"content": [str(exc)]}, status=status.HTTP_400_BAD_REQUEST)


class ConversationViewSet(viewsets.GenericViewSet):
    """Private conversations. A conversation is visible only to its participants (others get 404)."""

    permission_classes = [IsAuthenticated]
    lookup_value_regex = UUID_RE

    def _participations(self):
        return ConversationParticipant.objects.filter(user=self.request.user).select_related("conversation")

    def _participation_or_404(self, pk):
        participation = self._participations().filter(conversation_id=pk).first()
        if participation is None:
            raise svc.MessagingNotFound("Conversation not found.")
        return participation

    def _payloads(self, participations):
        participations = list(participations)
        ids = [p.conversation_id for p in participations]
        others = {
            cp.conversation_id: cp.user
            for cp in ConversationParticipant.objects.filter(conversation_id__in=ids)
            .exclude(user=self.request.user)
            .select_related("user")
        }
        last_ids = (
            Message.objects.filter(conversation_id__in=ids).values("conversation_id").annotate(m=Max("id")).values_list("m", flat=True)
        )
        last = {m.conversation_id: m for m in Message.objects.filter(id__in=list(last_ids))}
        return [conversation_payload(p, others.get(p.conversation_id), last.get(p.conversation_id), self.request) for p in participations]

    def list(self, request):
        try:
            limit = min(_int_param(request, "limit") or 50, 100)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=400)
        rows = (
            self._participations()
            .filter(conversation__last_message_at__isnull=False)
            .annotate(unread=svc.unread_subquery())
            .order_by(F("conversation__last_message_at").desc(), "-conversation__created_at")[:limit]
        )
        return Response(self._payloads(rows))

    def create(self, request):
        raw = request.data.get("user")
        try:
            target = User.objects.filter(pk=uuid.UUID(str(raw))).first()
        except ValueError:
            return Response({"user": ["Choose a valid user."]}, status=400)
        try:
            conversation, created = svc.get_or_create_direct_conversation(request.user, target)
        except (svc.MessagingNotFound, svc.MessagingForbidden) as exc:
            return _fail(exc)
        participation = self._participations().annotate(unread=svc.unread_subquery()).get(conversation=conversation)
        data = self._payloads([participation])[0]
        return Response(data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

    def retrieve(self, request, pk=None):
        try:
            self._participation_or_404(pk)
        except svc.MessagingNotFound as exc:
            return _fail(exc)
        participation = self._participations().annotate(unread=svc.unread_subquery()).get(conversation_id=pk)
        return Response(self._payloads([participation])[0])

    @action(detail=True, methods=["get", "post"], url_path="messages")
    def messages(self, request, pk=None):
        try:
            participation = self._participation_or_404(pk)
        except svc.MessagingNotFound as exc:
            return _fail(exc)
        conversation = participation.conversation
        if request.method == "POST":
            body = SendMessageSerializer(data=request.data)
            body.is_valid(raise_exception=True)
            try:
                message = svc.send_message(conversation, request.user, body.validated_data["content"])
            except (svc.MessagingNotFound, svc.MessagingForbidden, svc.MessagingInvalid) as exc:
                return _fail(exc)
            return Response(MessageSerializer(message, context={"request": request}).data, status=201)
        try:
            after, before, limit = _int_param(request, "after"), _int_param(request, "before"), _int_param(request, "limit")
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=400)
        rows, has_more = svc.fetch_messages(conversation, after=after, before=before, limit=limit or svc.DEFAULT_PAGE)
        return Response(
            {
                "results": MessageSerializer(rows, many=True, context={"request": request}).data,
                "has_more": has_more,
                "last_read_message_id": participation.last_read_message_id,
            }
        )

    @action(detail=True, methods=["post"])
    def read(self, request, pk=None):
        try:
            participation = self._participation_or_404(pk)
            up_to = _int_param_body(request.data.get("up_to"))
        except svc.MessagingNotFound as exc:
            return _fail(exc)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=400)
        marker = svc.mark_read(participation.conversation, request.user, up_to)
        return Response({"last_read_message_id": marker})


def _int_param_body(value):
    if value in (None, ""):
        return None
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError("'up_to' must be a whole number.")
    if number < 0:
        raise ValueError("'up_to' must not be negative.")
    return number


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def unread_count(request):
    return Response(svc.unread_summary(request.user))
