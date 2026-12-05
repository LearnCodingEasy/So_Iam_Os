"""Business rules for private 1-to-1 messaging (REST + polling; no WebSocket yet)."""

import logging

from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.db import IntegrityError, transaction
from django.db.models import Count, OuterRef, Q, Subquery
from django.db.models.functions import Coalesce

from social.models import Conversation, ConversationParticipant, Friendship, Message, SocialProfile
from social.services.blocking import is_blocked_between

logger = logging.getLogger(__name__)
User = get_user_model()

MAX_MESSAGE_LENGTH = 4000
DEFAULT_PAGE = 50
MAX_PAGE = 100


class MessagingNotFound(Exception):
    """The target user/conversation does not exist *for this caller* (also used to avoid leaking existence)."""


class MessagingForbidden(Exception):
    """The caller may not message this user (e.g. a block exists)."""


class MessagingInvalid(ValueError):
    """The message content is not acceptable."""


def direct_key(a_id, b_id):
    return ":".join(sorted([str(a_id), str(b_id)]))


def are_friends(a, b):
    return Friendship.objects.filter(Q(user1=a, user2=b) | Q(user1=b, user2=a)).exists()


def _is_discoverable(user):
    profile = SocialProfile.objects.filter(user=user).only("discoverable").first()
    return True if profile is None else profile.discoverable


def assert_can_message(sender, recipient):
    """Raise if ``sender`` may not message ``recipient``. Rules:
    not yourself; recipient exists & is active; not blocked either way; and the recipient is
    either a friend, discoverable, or someone you already have a conversation with."""
    if recipient is None or not recipient.is_active or recipient.pk == sender.pk:
        raise MessagingNotFound("User not found.")
    if is_blocked_between(sender, recipient):
        raise MessagingForbidden("You can't message this user.")
    already_talking = Conversation.objects.filter(direct_key=direct_key(sender.pk, recipient.pk)).exists()
    if not (already_talking or _is_discoverable(recipient) or are_friends(sender, recipient)):
        raise MessagingNotFound("User not found.")


def get_or_create_direct_conversation(user, recipient):
    """Return ``(conversation, created)``; never creates a second conversation for the same pair."""
    assert_can_message(user, recipient)
    key = direct_key(user.pk, recipient.pk)
    existing = Conversation.objects.filter(direct_key=key).first()
    if existing:
        return existing, False
    try:
        with transaction.atomic():
            conversation = Conversation.objects.create(direct_key=key)
            ConversationParticipant.objects.bulk_create(
                [ConversationParticipant(conversation=conversation, user=u) for u in (user, recipient)]
            )
        return conversation, True
    except IntegrityError:  # lost a race with the other participant
        return Conversation.objects.get(direct_key=key), False


def clean_content(content):
    content = (content or "").strip()
    if not content:
        raise MessagingInvalid("Write a message first.")
    if len(content) > MAX_MESSAGE_LENGTH:
        raise MessagingInvalid(f"Messages can be at most {MAX_MESSAGE_LENGTH} characters.")
    return content


def _other_participant(conversation, user):
    return (
        ConversationParticipant.objects.filter(conversation=conversation)
        .exclude(user=user)
        .select_related("user")
        .first()
    )


def send_message(conversation, sender, content):
    content = clean_content(content)
    if not ConversationParticipant.objects.filter(conversation=conversation, user=sender).exists():
        raise MessagingNotFound("Conversation not found.")
    other = _other_participant(conversation, sender)
    if other is None or not other.user.is_active:
        raise MessagingForbidden("You can't message this user.")
    if is_blocked_between(sender, other.user):
        raise MessagingForbidden("You can't message this user.")
    with transaction.atomic():
        message = Message.objects.create(conversation=conversation, sender=sender, content=content)
        Conversation.objects.filter(pk=conversation.pk).update(last_message_at=message.created_at)
        ConversationParticipant.objects.filter(conversation=conversation, user=sender).update(
            last_read_message_id=message.pk
        )
    _notify_new_message(conversation, sender, other.user)
    return message


def _notify_new_message(conversation, sender, recipient):
    """One unread notification per conversation (not one per message); never includes message text.
    A notification failure must not lose the message."""
    try:
        from notification.models import Notification, NotificationService

        already_unread = Notification.objects.filter(
            user=recipient,
            type=Notification.Type.SOCIAL,
            read_at__isnull=True,
            content_type=ContentType.objects.get_for_model(Conversation),
            object_id=str(conversation.pk),
        ).exists()
        if already_unread:
            return
        NotificationService.create(
            recipient,
            type=Notification.Type.SOCIAL,
            title="New message",
            message=f"{sender.full_name} sent you a message.",
            action_url=f"/social/messages?conversation={conversation.pk}",
            obj=conversation,
            metadata={"kind": "message", "conversation_id": str(conversation.pk), "sender_id": str(sender.pk)},
        )
    except Exception:
        logger.exception("Could not create the new-message notification")


def mark_read(conversation, user, up_to=None):
    """Advance the caller's read marker (never backwards). Returns the new marker."""
    participant = ConversationParticipant.objects.get(conversation=conversation, user=user)
    latest = Message.objects.filter(conversation=conversation).order_by("-id").values_list("id", flat=True).first() or 0
    target = latest if up_to is None else min(int(up_to), latest)
    if target > participant.last_read_message_id:
        participant.last_read_message_id = target
        participant.save(update_fields=["last_read_message_id"])
    return participant.last_read_message_id


def unread_subquery():
    """Per-participation count of other people's messages newer than the read marker (single query)."""
    return Coalesce(
        Subquery(
            Message.objects.filter(conversation=OuterRef("conversation_id"), id__gt=OuterRef("last_read_message_id"))
            .exclude(sender=OuterRef("user_id"))
            .values("conversation")
            .annotate(c=Count("id"))
            .values("c")
        ),
        0,
    )


def unread_summary(user):
    rows = (
        ConversationParticipant.objects.filter(user=user)
        .annotate(unread=unread_subquery())
        .filter(unread__gt=0)
        .values_list("unread", flat=True)
    )
    counts = list(rows)
    return {"unread_messages": sum(counts), "unread_conversations": len(counts)}


def fetch_messages(conversation, after=None, before=None, limit=DEFAULT_PAGE):
    """Oldest-first page. ``after`` = polling for newer messages; ``before`` = load older history."""
    limit = max(1, min(int(limit), MAX_PAGE))
    qs = Message.objects.filter(conversation=conversation).select_related("sender")
    if after is not None:
        rows = list(qs.filter(id__gt=after).order_by("id")[: limit + 1])
        return rows[:limit], len(rows) > limit
    if before is not None:
        qs = qs.filter(id__lt=before)
    rows = list(qs.order_by("-id")[: limit + 1])
    return list(reversed(rows[:limit])), len(rows) > limit
