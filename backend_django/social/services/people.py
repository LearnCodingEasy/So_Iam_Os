"""Business rules for the Social "people" (external contacts) feature.

Views stay thin; everything that is not HTTP plumbing lives here so it can be
tested directly and reused by future integrations.
"""

from urllib.parse import urlsplit, urlunsplit

from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone

from social.models import SocialCategory, SocialPerson

MAX_TAGS = 20
MAX_TAG_LENGTH = 40
ALLOWED_SCHEMES = ("http", "https")


class UrlError(ValueError):
    pass


def normalize_url(value):
    """Return a canonical http(s) URL, or ``""`` for blank input.

    Lower-cases scheme/host, drops the fragment and a trailing slash, and rejects
    other schemes (e.g. ``javascript:``) and embedded credentials.
    """
    value = (value or "").strip()
    if not value:
        return ""
    parts = urlsplit(value)
    if parts.scheme.lower() not in ALLOWED_SCHEMES or not parts.hostname:
        raise UrlError("Enter a valid link starting with http:// or https://.")
    if parts.username or parts.password:
        raise UrlError("The link must not contain a username or password.")
    path = parts.path.rstrip("/")
    netloc = parts.hostname.lower() + (f":{parts.port}" if parts.port else "")
    return urlunsplit((parts.scheme.lower(), netloc, path, parts.query, ""))


def normalize_tags(value):
    """Trim, drop blanks and de-duplicate tags case-insensitively (first spelling wins)."""
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise ValueError("Tags must be a list of text values.")
    seen, cleaned = set(), []
    for item in value:
        tag = " ".join(item.split())
        if not tag or tag.casefold() in seen:
            continue
        if len(tag) > MAX_TAG_LENGTH:
            raise ValueError(f"Each tag must be at most {MAX_TAG_LENGTH} characters.")
        seen.add(tag.casefold())
        cleaned.append(tag)
    if len(cleaned) > MAX_TAGS:
        raise ValueError(f"Use at most {MAX_TAGS} tags.")
    return cleaned


def _has_tag(tags, wanted):
    return any(isinstance(t, str) and t.casefold() == wanted for t in tags or [])


def _tag_contains(tags, needle):
    return any(isinstance(t, str) and needle in t.casefold() for t in tags or [])


def filter_people(queryset, params):
    """Apply the list filters from query-string ``params`` to a user-scoped queryset.

    Supported (all optional, combinable): ``search``, ``category`` (id or ``none``),
    ``platform``, ``industry``, ``tag`` and ``archived`` (``only`` | ``include``).
    Tags are stored as a JSON list, so tag matching is done in Python on the
    already user-scoped rows: this is Unicode-safe on SQLite and PostgreSQL alike.
    """
    archived = (params.get("archived") or "").lower()
    if archived == "only":
        queryset = queryset.filter(archived_at__isnull=False)
    elif archived != "include":
        queryset = queryset.filter(archived_at__isnull=True)

    category = (params.get("category") or "").strip()
    if category.lower() == "none":
        queryset = queryset.filter(category__isnull=True)
    elif category:
        try:
            queryset = queryset.filter(category_id=int(category))
        except ValueError:
            return queryset.none()

    platform = (params.get("platform") or "").strip()
    if platform:
        queryset = queryset.filter(platform=platform)

    industry = (params.get("industry") or "").strip()
    if industry:
        queryset = queryset.filter(industry__iexact=industry)

    tag = " ".join((params.get("tag") or "").split()).casefold()
    if tag:
        ids = [pk for pk, tags in queryset.values_list("pk", "tags") if _has_tag(tags, tag)]
        queryset = queryset.filter(pk__in=ids)

    search = " ".join((params.get("search") or "").split())
    if search:
        needle = search.casefold()
        text_match = (
            Q(name__icontains=search)
            | Q(industry__icontains=search)
            | Q(notes__icontains=search)
            | Q(profile_url__icontains=search)
            | Q(category__name__icontains=search)
        )
        tag_ids = [pk for pk, tags in queryset.values_list("pk", "tags") if _tag_contains(tags, needle)]
        queryset = queryset.filter(text_match | Q(pk__in=tag_ids))
    return queryset


def people_facets(user):
    """Counts and the *real* stored values to offer as filter options."""
    people = SocialPerson.objects.filter(user=user)
    active = people.filter(archived_at__isnull=True)
    tags = {}
    for row in active.values_list("tags", flat=True):
        for tag in row or []:
            if isinstance(tag, str):
                tags.setdefault(tag.casefold(), tag)
    industries = {}
    for value in active.exclude(industry="").values_list("industry", flat=True):
        industries.setdefault(value.casefold(), value)
    return {
        "total": active.count(),
        "uncategorized": active.filter(category__isnull=True).count(),
        "archived": people.filter(archived_at__isnull=False).count(),
        "platforms": sorted(set(active.exclude(platform="").values_list("platform", flat=True))),
        "industries": sorted(industries.values(), key=str.casefold),
        "tags": sorted(tags.values(), key=str.casefold),
    }


def categories_with_counts(queryset):
    return queryset.annotate(
        people_count=Count("people", filter=Q(people__archived_at__isnull=True), distinct=True)
    )


@transaction.atomic
def archive_category(category):
    """Archive a section and move all of its people to "Uncategorized". Returns the number moved."""
    moved = SocialPerson.objects.filter(user=category.user, category=category).update(category=None)
    if category.archived_at is None:
        category.archived_at = timezone.now()
        category.save(update_fields=["archived_at", "updated_at"])
    return moved


def archive_person(person):
    if person.archived_at is None:
        person.archived_at = timezone.now()
        person.save(update_fields=["archived_at", "updated_at"])
    return person


def person_url_conflict(user, profile_url, exclude_pk=None):
    """Return the active person that already uses ``profile_url`` (or ``None``)."""
    if not profile_url:
        return None
    qs = SocialPerson.objects.filter(user=user, profile_url=profile_url, archived_at__isnull=True)
    if exclude_pk:
        qs = qs.exclude(pk=exclude_pk)
    return qs.first()


def restore_person(person):
    """Un-archive a person; raises ``ValueError`` if an active person already has the same link."""
    if person.archived_at is not None:
        if person_url_conflict(person.user, person.profile_url, exclude_pk=person.pk):
            raise ValueError("Another saved person already uses this profile link.")
        person.archived_at = None
        person.save(update_fields=["archived_at", "updated_at"])
    return person
