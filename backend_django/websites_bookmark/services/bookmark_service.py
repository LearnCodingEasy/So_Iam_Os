from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from websites_bookmark.models import BookmarkSite


def visible_bookmarks(user):
    """Shared bookmarks plus the authenticated user's bookmarks."""
    queryset = BookmarkSite.objects.all()

    if user and user.is_authenticated:
        return queryset.filter(Q(user__isnull=True) | Q(user=user))

    return queryset.filter(user__isnull=True)


def owned_bookmarks(user):
    if not user or not user.is_authenticated:
        return BookmarkSite.objects.none()
    return BookmarkSite.objects.filter(user=user)


def create_bookmark(*, user, data):
    if not user or not user.is_authenticated:
        raise ValidationError("يجب تسجيل الدخول لإضافة رابط.")

    bookmark = BookmarkSite(user=user, **data)
    bookmark.full_clean()
    bookmark.save()
    return bookmark


def update_bookmark(*, bookmark, data):
    for field, value in data.items():
        setattr(bookmark, field, value)

    bookmark.full_clean()
    bookmark.save()
    return bookmark


def delete_bookmark(*, bookmark):
    bookmark.delete()


@transaction.atomic
def reorder_bookmarks(*, user, ordered_ids):
    if not user or not user.is_authenticated:
        raise ValidationError("يجب تسجيل الدخول لتحديث الترتيب.")

    if len(ordered_ids) != len(set(ordered_ids)):
        raise ValidationError("لا يجوز تكرار معرّفات الروابط.")

    bookmarks = list(
        owned_bookmarks(user).filter(id__in=ordered_ids)
    )
    bookmarks_by_id = {bookmark.id: bookmark for bookmark in bookmarks}

    if len(bookmarks_by_id) != len(ordered_ids):
        raise ValidationError(
            "يجب أن تحتوي القائمة على روابطك فقط، وأن تكون جميع المعرّفات موجودة."
        )

    now = timezone.now()
    for sort_order, bookmark_id in enumerate(ordered_ids):
        bookmark = bookmarks_by_id[bookmark_id]
        bookmark.sort_order = sort_order
        bookmark.updated_at = now

    BookmarkSite.objects.bulk_update(
        bookmarks,
        fields=["sort_order", "updated_at"],
    )
    return [bookmarks_by_id[bookmark_id] for bookmark_id in ordered_ids]
