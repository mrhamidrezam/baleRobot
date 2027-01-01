"""Ordered update routing for polling and webhooks."""

from __future__ import annotations

import inspect
from collections.abc import Awaitable, Callable
from typing import TypeVar

from .types import Update
from .types.updates import UPDATE_KINDS

Predicate = Callable[[Update], bool]
Handler = Callable[[Update], Awaitable[None] | None]
H = TypeVar("H", bound=Handler)


class Router:
    """Run the first matching handler. Predicates are synchronous."""

    def __init__(self, *, username: str | None = None) -> None:
        self.username = username.lstrip("@").casefold() if username else None
        self._routes: list[tuple[Predicate, Handler]] = []

    def on(self, predicate: Predicate) -> Callable[[H], H]:
        """Register a custom Update predicate."""

        def register(handler: H) -> H:
            self._routes.append((predicate, handler))
            return handler

        return register

    def event(self, kind: str) -> Callable[[H], H]:
        """Match message, edited_message, callback_query or pre_checkout_query."""
        if kind not in UPDATE_KINDS:
            raise ValueError(f"Unknown update kind {kind!r}")
        return self.on(lambda update: update.kind == kind)

    def command(self, name: str) -> Callable[[H], H]:
        """Match a command on new messages and ignore other bots' mentions."""
        command = name.removeprefix("/")
        if not command or "@" in command or any(c.isspace() for c in command):
            raise ValueError("Expected one command name")

        def matches(update: Update) -> bool:
            message = update.message
            if not message or not message.text or message.command != command:
                return False
            token = message.text.split(maxsplit=1)[0]
            _, separator, target = token.partition("@")
            return not separator or target.casefold() == self.username

        return self.on(matches)

    def message(
        self, *, content_type: str | None = None, chat_type: str | None = None
    ) -> Callable[[H], H]:
        """Filter new messages by content and conversation type."""

        def matches(update: Update) -> bool:
            msg = update.message
            return (
                msg is not None
                and (content_type is None or msg.content_type == content_type)
                and (chat_type is None or (msg.chat is not None and msg.chat.type == chat_type))
            )

        return self.on(matches)

    def callback(self, data: str) -> Callable[[H], H]:
        """Match callback data exactly."""
        return self.on(lambda u: u.callback_query is not None and u.callback_query.data == data)

    def _match(self, update: Update) -> Handler | None:
        return next((handler for test, handler in self._routes if test(update)), None)

    async def __call__(self, update: Update) -> None:
        """Dispatch an update from run_polling or an async webhook."""
        handler = self._match(update)
        if handler is not None:
            result = handler(update)
            if inspect.isawaitable(result):
                await result

    def dispatch_sync(self, update: Update) -> None:
        """Pass this method to run_polling_sync with synchronous handlers."""
        handler = self._match(update)
        if handler is not None:
            result = handler(update)
            if inspect.isawaitable(result):
                if inspect.iscoroutine(result):
                    result.close()
                raise TypeError("Use async polling for awaitable handlers")
