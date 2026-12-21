import json
from urllib.parse import urlparse

from django.conf import settings
from channels.generic.websocket import AsyncWebsocketConsumer


class DebugConsoleConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        if not getattr(settings, "SO_IAM_OS_DEBUG_CONSOLE", False):
            await self.close(code=4403)
            return

        origin = next(
            (value.decode("utf-8", errors="ignore")
             for key, value in self.scope.get("headers", [])
             if key == b"origin"),
            "",
        )
        allowed = set(getattr(settings, "CORS_ALLOWED_ORIGINS", []))
        # If an Origin is supplied, it must be explicitly allowed. Missing
        # Origin is retained for non-browser local diagnostics.
        if origin and allowed and origin not in allowed:
            await self.close(code=4403)
            return

        self.group_name = "debug_console"
        channel_layer = self.channel_layer
        if channel_layer is None:
            await self.close(code=1011)
            return

        await channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        await self.send(text_data=json.dumps({
            "type": "system",
            "source": "DJANGO",
            "level": "success",
            "message": "Debug Console connected",
        }))

    async def disconnect(self, close_code):
        if hasattr(self, "group_name") and self.channel_layer is not None:
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def send_log(self, event):
        await self.send(text_data=json.dumps(event["data"], default=str))
