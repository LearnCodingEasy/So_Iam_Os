"""Single source of truth for user blocking. Every Social feature must go through these helpers
so a block cannot be bypassed through another feature."""

from django.db import transaction
from django.db.models import Q

from social.models import Follow, Friendship, FriendshipRequest, UserBlock


def blocked_user_ids(user):
    """Ids of every user who is blocked by ``user`` or has blocked ``user``."""
    rows = UserBlock.objects.filter(Q(blocker=user) | Q(blocked=user)).values_list("blocker_id", "blocked_id")
    return {uid for pair in rows for uid in pair} - {user.pk}


def is_blocked_between(a, b):
    return UserBlock.objects.filter(Q(blocker=a, blocked=b) | Q(blocker=b, blocked=a)).exists()


@transaction.atomic
def block_user(blocker, target):
    """Block ``target`` and sever the existing relationship. Returns True if a new block was created."""
    _, created = UserBlock.objects.get_or_create(blocker=blocker, blocked=target)
    pair = Q(user1=blocker, user2=target) | Q(user1=target, user2=blocker)
    Friendship.objects.filter(pair).delete()
    FriendshipRequest.objects.filter(
        Q(sender=blocker, receiver=target) | Q(sender=target, receiver=blocker),
        status=FriendshipRequest.Status.PENDING,
    ).update(status=FriendshipRequest.Status.CANCELLED)
    Follow.objects.filter(Q(follower=blocker, following=target) | Q(follower=target, following=blocker)).delete()
    return created


def unblock_user(blocker, target):
    deleted, _ = UserBlock.objects.filter(blocker=blocker, blocked=target).delete()
    return deleted > 0
