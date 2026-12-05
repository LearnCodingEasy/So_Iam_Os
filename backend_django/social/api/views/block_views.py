import uuid

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from social.api.serializers.messaging_serializers import minimal_user
from social.models import UserBlock
from social.services import blocking

User = get_user_model()


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def blocks(request):
    """GET: people *you* blocked. POST ``{"user": id}``: block someone (also ends friendship/follows)."""
    if request.method == "GET":
        rows = UserBlock.objects.filter(blocker=request.user).select_related("blocked").order_by("-created_at")
        return Response([{**minimal_user(b.blocked), "blocked_at": b.created_at} for b in rows])
    try:
        target = User.objects.filter(pk=uuid.UUID(str(request.data.get("user")))).first()
    except ValueError:
        return Response({"user": ["Choose a valid user."]}, status=status.HTTP_400_BAD_REQUEST)
    if target is None:
        return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)
    if target.pk == request.user.pk:
        return Response({"detail": "You cannot block yourself."}, status=status.HTTP_400_BAD_REQUEST)
    created = blocking.block_user(request.user, target)
    return Response({**minimal_user(target), "blocked": True}, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def unblock(request, pk):
    target = User.objects.filter(pk=pk).first()
    if target is None or not blocking.unblock_user(request.user, target):
        return Response({"detail": "This user is not blocked."}, status=status.HTTP_404_NOT_FOUND)
    return Response(status=status.HTTP_204_NO_CONTENT)
