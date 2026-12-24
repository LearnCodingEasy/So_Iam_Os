from collections import Counter
from urllib.parse import urlsplit

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F, Q
from django.utils import timezone

from websites_bookmark.models import BookmarkSite


def visible_bookmarks(user):
    """Shared bookmarks plus the authenticated user's bookmarks."""
    queryset = BookmarkSite.objects.all()

    if user and user.is_authenticated:
        return queryset.filter(Q(is_shared=True) | Q(user=user))

    return queryset.filter(is_shared=True)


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


def record_bookmark_visit(*, bookmark):
    now = timezone.now()
    BookmarkSite.objects.filter(pk=bookmark.pk).update(
        visit_count=F("visit_count") + 1,
        last_visited_at=now,
    )
    bookmark.refresh_from_db(fields=["visit_count", "last_visited_at"])
    return bookmark


def get_bookmark_facets(user):
    """Return available categories, folders, and tags counts for frontend filters."""
    queryset = visible_bookmarks(user).filter(is_archived=False)

    categories = Counter()
    folders = Counter()
    tags = Counter()

    for row in queryset.values("category", "folder", "tags"):
        if row["category"]:
            categories[row["category"]] += 1
        if row["folder"]:
            folders[row["folder"]] += 1
        for tag in row["tags"] or []:
            tags[tag] += 1

    return {
        "categories": [
            {"name": name, "count": count}
            for name, count in categories.most_common()
        ],
        "folders": [
            {"name": name, "count": count}
            for name, count in folders.most_common()
        ],
        "tags": [
            {"name": name, "count": count}
            for name, count in tags.most_common()
        ],
    }


def _extract_host(url):
    if not url or not url.startswith(("http://", "https://")):
        return ""
    return (urlsplit(url).hostname or "").lower()


def get_similar_bookmarks(*, bookmark, user, limit=6):
    """Find bookmarks sharing category, tags, or domain, plus manual alternatives."""
    candidates = (
        visible_bookmarks(user)
        .filter(is_archived=False)
        .exclude(pk=bookmark.pk)
    )

    target_host = _extract_host(bookmark.url)
    target_tags = set(bookmark.tags or [])
    target_category = (bookmark.category or "").strip().lower()

    scored = []
    for candidate in candidates:
        score = 0
        reasons = []

        if target_category and (candidate.category or "").strip().lower() == target_category:
            score += 3
            reasons.append("نفس القسم")

        overlap = target_tags.intersection(set(candidate.tags or []))
        if overlap:
            score += len(overlap) * 2
            reasons.append(f"وسوم مشتركة: {', '.join(sorted(overlap))}")

        candidate_host = _extract_host(candidate.url)
        if target_host and candidate_host == target_host:
            score += 2
            reasons.append("نفس النطاق")

        if score > 0:
            scored.append((score, candidate, reasons))

    scored.sort(key=lambda item: (-item[0], item[1].sort_order, item[1].id))

    similar_items = [
        {
            "id": item.id,
            "title": item.title,
            "url": item.url,
            "link_kind": item.link_kind,
            "category": item.category,
            "tags": item.tags,
            "score": score,
            "reasons": reasons,
            "source": "catalog",
        }
        for score, item, reasons in scored[:limit]
    ]

    manual_items = [
        {
            "id": None,
            "title": alt.get("title", ""),
            "url": alt.get("url", ""),
            "link_kind": "external",
            "category": bookmark.category,
            "tags": bookmark.tags,
            "score": None,
            "reasons": [alt.get("reason") or "بديل مضاف يدويًا"],
            "source": "manual",
        }
        for alt in (bookmark.alternatives or [])
    ]

    return {
        "manual_alternatives": manual_items,
        "similar_bookmarks": similar_items,
    }


@transaction.atomic
def reorder_bookmarks(*, user, ordered_ids):
    if not user or not user.is_authenticated:
        raise ValidationError("يجب تسجيل الدخول لتحديث الترتيب.")

    if len(ordered_ids) != len(set(ordered_ids)):
        raise ValidationError("لا يجوز تكرار معرّفات الروابط.")

    bookmarks = list(owned_bookmarks(user).filter(id__in=ordered_ids))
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
