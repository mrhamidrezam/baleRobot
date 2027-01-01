"""Small application wrapper for a single async bot."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any, TypeVar

from . import filters
from .client import AsyncBaleClient
from .context import Context
from .polling import run_polling
from .router import Predicate, Router, resolve
from .state import Storage
from .types import Update

C = TypeVar("C", bound=Callable[[Context], Awaitable[Any] | None])


class Bot:
    """Create a bot with context handlers. run() owns its HTTP session."""

    def __init__(
        self,
        token: str,
        *,
        username: str | None = None,
        storage: Storage | None = None,
        namespace: str | None = None,
        **options: Any,
    ) -> None:
        self.client = AsyncBaleClient(token, **options)
        self.router = Router(username=username, storage=storage, namespace=namespace)
        self._stop = asyncio.Event()
        self._running = False

    def on(self, *checks: Predicate) -> Callable[[C], C]:
        def register(func: C) -> C:
            @self.router.on(*checks)
            async def invoke(u: Update) -> None:
                await resolve(func(self.client.bind(u)))

            return func

        return register

    def on_command(self, name: str, *aliases: str) -> Callable[[C], C]:
        return self.on(filters.command(name, *aliases, username=self.router.username))

    def on_message(self, *checks: Predicate) -> Callable[[C], C]:
        return self.on(filters.event("message"), *checks)

    def on_callback(self, prefix: str = "") -> Callable[[C], C]:
        return self.on(filters.callback(prefix))

    def stop(self) -> None:
        self._stop.set()

    async def start(self, **options: Any) -> None:
        """Run once. Use await start() when an event loop is already running."""
        if self._running or self.client.http.is_closed:
            raise RuntimeError("Bot already started")
        self._running = True
        try:
            async with self.client:
                await run_polling(self.client, self.router, stop_event=self._stop, **options)
        finally:
            self._running = False

    def run(self, **options: Any) -> None:
        asyncio.run(self.start(**options))
