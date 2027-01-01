"""Ordered routing with nested routers and sync or async middleware."""

from __future__ import annotations

import asyncio
import inspect
from collections.abc import Awaitable, Callable
from typing import Any, TypeVar

from . import filters
from .state import MemoryStorage, State, Storage
from .types import Update
from .types.updates import UPDATE_KINDS
from .webhook import parse_update

Predicate = Callable[[Update], bool | Awaitable[bool]]
Handler = Callable[[Update], Awaitable[None] | None]
Middleware = Callable[[Update, Handler], Awaitable[None] | None]
H = TypeVar("H", bound=Handler)
F = TypeVar("F", bound=Callable[..., Any])


async def resolve(value: Any) -> Any:
    return await value if inspect.isawaitable(value) else value


def _sync(value: Any) -> Any:
    if inspect.isawaitable(value):
        if inspect.iscoroutine(value):
            value.close()
        raise TypeError("Use async polling for awaitable handlers or filters")
    return value


class _StoredCheck:
    """Offload blocking state lookups only during async dispatch."""

    def __init__(self, check: Callable[[Update], bool]) -> None:
        self.check = check

    def __call__(self, u: Update) -> bool:
        return self.check(u)


async def _matches(checks: tuple[Predicate, ...], update: Update) -> bool:
    for check in checks:
        result = (
            asyncio.to_thread(check, update) if isinstance(check, _StoredCheck) else check(update)
        )
        if not await resolve(result):
            return False
    return True


class Router:
    """First matching handler wins. Middleware wraps matched handlers in registration order."""

    def __init__(
        self,
        *,
        username: str | None = None,
        storage: Storage | None = None,
        namespace: str | None = None,
    ) -> None:
        self.username = username.lstrip("@").casefold() if username else None
        self.storage = storage if storage is not None else MemoryStorage()
        self.namespace = namespace or self.username or "default"
        self._routes: list[tuple[tuple[Predicate, ...], Handler] | Router] = []
        self._middleware: list[Middleware] = []
        self._hooks: dict[str, list[Callable[..., Any]]] = {
            "startup": [],
            "shutdown": [],
            "error": [],
            "connect": [],
            "disconnect": [],
        }
        self._parent: Router | None = None

    def include_router(self, child: Router) -> None:
        """Mount once, preserving the child's storage and namespace."""
        node: Router | None = self
        while node is not None:
            if node is child:
                raise ValueError("Router cycle")
            node = node._parent
        if child._parent is not None:
            raise ValueError("Router already mounted")
        child._parent = self
        self._routes.append(child)

    def middleware(self, func: Middleware) -> Middleware:
        self._middleware.append(func)
        return func

    def on_startup(self, func: F) -> F:
        self._hooks["startup"].append(func)
        return func

    def on_shutdown(self, func: F) -> F:
        self._hooks["shutdown"].append(func)
        return func

    def on_connect(self, func: F) -> F:
        self._hooks["connect"].append(func)
        return func

    def on_disconnect(self, func: F) -> F:
        self._hooks["disconnect"].append(func)
        return func

    def on_error(self, func: F) -> F:
        self._hooks["error"].append(func)
        return func

    def hooks(self, kind: str):
        yield from self._hooks[kind]
        for entry in self._routes:
            if isinstance(entry, Router):
                yield from entry.hooks(kind)

    def on(self, *predicates: Predicate) -> Callable[[H], H]:
        """Combine predicates with AND, short circuiting in registration order."""

        def register(handler: H) -> H:
            self._routes.append((predicates, handler))
            return handler

        return register

    def remove(self, handler: Handler) -> None:
        self._routes[:] = [r for r in self._routes if isinstance(r, Router) or r[1] is not handler]

    def event(self, kind: str) -> Callable[[H], H]:
        if kind not in UPDATE_KINDS:
            raise ValueError(f"Unknown update kind {kind!r}")
        return self.on(filters.event(kind))

    def command(self, name: str, *aliases: str) -> Callable[[H], H]:
        return self.on(filters.command(name, *aliases, username=self.username))

    def message(
        self, *checks: Predicate, content_type: str | None = None, chat_type: str | None = None
    ) -> Callable[[H], H]:
        return self.on(
            filters.event("message"),
            lambda u: content_type is None or filters.content(content_type)(u),
            lambda u: chat_type is None or filters.chat_type(chat_type)(u),
            *checks,
        )

    def callback(self, data: str) -> Callable[[H], H]:
        return self.on(lambda u: u.callback_query is not None and u.callback_query.data == data)

    def state_for(self, update: Update) -> State:
        return State.for_update(self.storage, self.namespace, update)

    def at_state(self, name: str | None, *checks: Predicate) -> Callable[[H], H]:
        def matches(u: Update) -> bool:
            if u.effective_user is None and (not u.message or u.message.chat_id is None):
                return False
            return self.state_for(u).get_state() == name

        predicate: Predicate = (
            matches if isinstance(self.storage, MemoryStorage) else _StoredCheck(matches)
        )
        return self.on(filters.event("message"), *checks, predicate)

    def _entries(self, parents: tuple[Router, ...] = ()):
        path = (*parents, self)
        for entry in self._routes:
            if isinstance(entry, Router):
                yield from entry._entries(path)
            else:
                yield (path, *entry)

    @staticmethod
    def _wrap(path: tuple[Router, ...], handler: Handler, sync: bool) -> Handler:
        def wrap(mw: Middleware, next_handler: Handler) -> Handler:
            if sync:
                return lambda u: _sync(mw(u, next_handler))
            return lambda u: resolve(mw(u, next_handler))

        if not sync:
            original = handler

            def invoke(u: Update) -> Awaitable[None]:
                return resolve(original(u))

            handler = invoke
        for router in reversed(path):
            for mw in reversed(router._middleware):
                handler = wrap(mw, handler)
        return handler

    async def feed(self, payload: Update | dict[str, Any] | str | bytes) -> bool:
        update = payload if isinstance(payload, Update) else parse_update(payload)
        path = (self,)
        try:
            for path, checks, handler in self._entries():
                if await _matches(checks, update):
                    await resolve(self._wrap(path, handler, False)(update))
                    return True
        except Exception as exc:
            for router in reversed(path):
                if router._hooks["error"]:
                    for hook in router._hooks["error"]:
                        await resolve(hook(update, exc))
                    return True
            raise
        return False

    async def __call__(self, update: Update) -> None:
        await self.feed(update)

    def dispatch_sync(self, update: Update) -> None:
        path = (self,)
        try:
            for path, checks, handler in self._entries():
                if all(_sync(check(update)) for check in checks):
                    _sync(self._wrap(path, handler, True)(update))
                    return
        except Exception as exc:
            for router in reversed(path):
                if router._hooks["error"]:
                    for hook in router._hooks["error"]:
                        _sync(hook(update, exc))
                    return
            raise
