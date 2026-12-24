import ipaddress
import re
from urllib.parse import urlsplit

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator


_DOMAIN_LABEL_RE = re.compile(
    r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$"
)


def validate_bookmark_url(url, link_kind):
    """Validate a module path or an absolute external HTTP(S) URL."""
    if not isinstance(url, str) or not url.strip():
        raise ValidationError("الرابط مطلوب.")

    if url != url.strip():
        raise ValidationError(
            "يجب ألا يحتوي الرابط على مسافات في بدايته أو نهايته."
        )

    if any(ord(char) < 32 or char.isspace() for char in url):
        raise ValidationError(
            "الرابط يحتوي على مسافات أو محارف غير مسموح بها."
        )

    if "\\" in url:
        raise ValidationError("الرابط يحتوي على محرف غير مسموح به.")

    if link_kind == "module":
        if not url.startswith("/") or url.startswith("//"):
            raise ValidationError(
                "رابط module يجب أن يبدأ بـ / وألا يكون رابطًا خارجيًا."
            )

        parsed = urlsplit(url)
        if parsed.scheme or parsed.netloc:
            raise ValidationError("رابط module يجب أن يكون مسارًا داخليًا.")
        return

    if link_kind != "external":
        raise ValidationError("نوع الرابط غير صالح.")

    if not url.startswith(("http://", "https://")):
        raise ValidationError(
            "رابط external يجب أن يبدأ بـ http:// أو https://."
        )

    try:
        parsed = urlsplit(url)
        _ = parsed.port
    except ValueError as exc:
        raise ValidationError("صيغة الرابط الخارجي غير صالحة.") from exc

    if not parsed.netloc or not parsed.hostname:
        raise ValidationError("الرابط الخارجي يجب أن يحتوي على نطاق صالح.")

    if parsed.username is not None or parsed.password is not None:
        raise ValidationError("لا يُسمح ببيانات دخول ضمن الرابط.")

    try:
        URLValidator(schemes=["http", "https"])(url)
    except ValidationError as exc:
        raise ValidationError("صيغة الرابط الخارجي غير صالحة.") from exc

    hostname = parsed.hostname.rstrip(".")

    try:
        ipaddress.ip_address(hostname)
        return
    except ValueError:
        pass

    try:
        ascii_hostname = hostname.encode("idna").decode("ascii")
    except UnicodeError as exc:
        raise ValidationError("اسم النطاق غير صالح.") from exc

    if len(ascii_hostname) > 253:
        raise ValidationError("اسم النطاق أطول من المسموح.")

    labels = ascii_hostname.split(".")
    if len(labels) < 2 or any(
        not label or len(label) > 63 or not _DOMAIN_LABEL_RE.fullmatch(label)
        for label in labels
    ):
        raise ValidationError("الرابط الخارجي يجب أن يحتوي على نطاق صالح.")


def validate_alternatives(alternatives):
    """Validate and normalize a list of alternative/similar site entries."""
    if alternatives is None:
        return []

    if not isinstance(alternatives, list):
        raise ValidationError("يجب أن تكون البدائل قائمة.")

    normalized = []
    seen_urls = set()

    for item in alternatives:
        if not isinstance(item, dict):
            raise ValidationError(
                "كل بديل يجب أن يكون كائنًا يحتوي على title و url.")

        title = (item.get("title") or "").strip()
        url = (item.get("url") or "").strip()
        reason = (item.get("reason") or "").strip()

        if not title:
            raise ValidationError("اسم الموقع البديل مطلوب.")

        validate_bookmark_url(url, "external")

        if url in seen_urls:
            continue
        seen_urls.add(url)

        normalized.append(
            {
                "title": title[:160],
                "url": url[:2048],
                "reason": reason[:300],
            }
        )

    return normalized
