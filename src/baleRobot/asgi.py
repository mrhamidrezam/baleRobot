"""Dependency-free ASGI webhook endpoint for Bale updates."""

from __future__ import annotations

import json
from typing import Any

from .router import Handler, Router, resolve
from .webhook import parse_update


class WebhookApp:
    """Serve an exact, private HTTPS path behind an ASGI server."""

    def __init__(self, handler: Handler, *, path: str, max_bytes: int = 1_048_576) -> None:
        if not path.startswith("/") or path == "/" or "?" in path or "#" in path:
            raise ValueError("Expected a non-root absolute path")
        if max_bytes <= 0:
            raise ValueError("Expected a positive body limit")
        self.path = path
        self.handler = handler
        self.max_bytes = max_bytes

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope["type"] == "lifespan":
            while True:
                event = await receive()
                phase = event["type"].split(".")[-1]
                if isinstance(self.handler, Router):
                    hooks = list(self.handler.hooks(phase))
                    if phase == "shutdown":
                        hooks.reverse()
                    for hook in hooks:
                        await resolve(hook())
                await send({"type": event["type"] + ".complete"})
                if phase == "shutdown":
                    return
        if scope["type"] == "websocket":
            await send({"type": "websocket.close", "code": 1008})
            return

        async def respond(status: int) -> None:
            await send({"type": "http.response.start", "status": status, "headers": []})
            await send({"type": "http.response.body", "body": b"OK" if status == 200 else b""})

        if scope["path"] != self.path:
            return await respond(404)
        if scope["method"] != "POST":
            return await respond(405)
        body = bytearray()
        while True:
            packet = await receive()
            if packet["type"] == "http.disconnect":
                return
            body.extend(packet.get("body", b""))
            if len(body) > self.max_bytes:
                return await respond(413)
            if not packet.get("more_body", False):
                break
        try:
            raw = json.loads(body)
            if not isinstance(raw, dict) or type(raw.get("update_id")) is not int:
                return await respond(400)
            update = parse_update(raw)
        except (ValueError, TypeError, RecursionError):
            return await respond(400)
        await resolve(self.handler(update))
        await respond(200)
