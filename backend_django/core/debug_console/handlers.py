"""Forward safe Django log records to the Live Debug Console."""
import asyncio
import logging
import re

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


_SECRET_PATTERNS = (
    (re.compile(
        r"(?i)(authorization\s*[:=]\s*bearer\s+)[^\s,;]+"), r"\1[REDACTED]"),
    (re.compile(
        r"(?i)(api[_-]?key|access[_-]?token|refresh[_-]?token|password|secret)(\s*[:=]\s*)[^\s,;]+"), r"\1\2[REDACTED]"),
)


def _safe_message(value):
    message = str(value or "")
    for pattern, replacement in _SECRET_PATTERNS:
        message = pattern.sub(replacement, message)
    return message[:8000]


class WebSocketLogHandler(logging.Handler):
    """Publish backend logs; never let telemetry failures break application work."""

    def emit(self, record):
        try:
            channel_layer = get_channel_layer()
            if channel_layer is None:
                return

            data = {
                "type": "log",
                "source": "AI" if record.name == "ai" or record.name.startswith("ai.") else "DJANGO",
                "level": self.get_level(record.levelname),
                "message": _safe_message(self.format(record)),
                "logger": record.name,
                "timestamp": record.created,
                "module": record.module,
                "function": record.funcName,
                "line": record.lineno,
            }
            if record.exc_info:
                data["exception"] = _safe_message(
                    logging.Formatter().formatException(record.exc_info)
                )[:12000]
            top_logger = record.name.split(".")[0].upper()
            source = top_logger if top_logger in {
                "AI", "AGENTS", "AUTOMATION", "CELERY", "CORE", "TASKS", "PROJECTS", "SQL"
            } else "DJANGO"
            message = {"type": "send_log", "data": data}
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                async_to_sync(channel_layer.group_send)(
                    "debug_console", message)
            else:
                loop.create_task(channel_layer.group_send(
                    "debug_console", message))
        except Exception:
            # Observability must never interrupt the request being observed.
            self.handleError(record)

    @staticmethod
    def get_level(level_name):
        return {
            "DEBUG": "debug",
            "INFO": "info",
            "WARNING": "warn",
            "ERROR": "error",
            "CRITICAL": "error",
        }.get(level_name, "info")
