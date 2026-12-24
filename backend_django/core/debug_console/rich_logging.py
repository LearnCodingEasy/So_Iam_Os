import logging
from rich.console import Console
from rich.logging import RichHandler
from rich.panel import Panel
from rich.traceback import install as install_rich_traceback

# تفعيل Traceback ملون ومرتب في التيرمينال لكل المشروع
install_rich_traceback(show_locals=False, word_wrap=True)

console = Console(force_terminal=True, width=160)


class GlobalRichHandler(RichHandler):
    """Rich terminal handler formatted cleanly for SO_IAM_OS apps."""

    def __init__(self, *args, **kwargs):
        super().__init__(
            console=console,
            show_time=True,
            show_level=True,
            show_path=True,
            rich_tracebacks=True,
            tracebacks_show_locals=False,
            tracebacks_word_wrap=False,
            markup=True,
            *args,
            **kwargs,
        )


def log_app_event(logger_name: str, level: str, title: str, details: dict | None = None, exc: Exception | None = None):
    """
    دالة موحّدة (Global) لأي تطبيق في المشروع.
    بتبعت رسالة منظمة للتيرمينال (عبر Rich) وفي نفس الوقت بتوصل للـ Live Debug Console.
    """
    logger = logging.getLogger(logger_name)
    msg = title
    if details:
        safe_parts = [f"{k}={v}" for k, v in details.items()]
        msg = f"{title} | " + " • ".join(safe_parts)

    log_fn = getattr(logger, level.lower(), logger.info)
    log_fn(msg, exc_info=bool(exc))
