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
            "يجب ألا يحتوي الرابط على مسافات في بدايته أو نهايته.")

    if any(ord(char) < 32 or char.isspace() for char in url):
        raise ValidationError(
            "الرابط يحتوي على مسافات أو محارف غير مسموح بها.")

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
        # الوصول إلى port يكشف أرقام المنافذ غير الصالحة.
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
