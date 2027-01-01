"""Conversation state scoped to a bot, chat, topic and sender."""

from __future__ import annotations

import asyncio
import json
import sqlite3
import threading
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from .types import Update


class Storage(Protocol):
    def read(self, key: str) -> dict[str, str]: ...
    def update(self, key: str, fields: dict[str, str]) -> None: ...
    def clear(self, key: str) -> None: ...


class MemoryStorage:
    def __init__(self) -> None:
        self._data: dict[str, dict[str, str]] = {}
        self._lock = threading.Lock()

    def read(self, key: str) -> dict[str, str]:
        with self._lock:
            return self._data.get(key, {}).copy()

    def update(self, key: str, fields: dict[str, str]) -> None:
        with self._lock:
            self._data.setdefault(key, {}).update(fields)

    def clear(self, key: str) -> None:
        with self._lock:
            self._data.pop(key, None)


class SQLiteStorage:
    """Each operation owns its connection. Use a real database file."""

    def __init__(self, path: str | Path) -> None:
        if str(path) in ("", ":memory:"):
            raise ValueError("Use MemoryStorage for volatile data")
        self.path = Path(path).resolve()
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS bale_state "
                "(session TEXT, field TEXT, value TEXT, PRIMARY KEY(session,field))"
            )

    def read(self, key: str) -> dict[str, str]:
        with closing(sqlite3.connect(self.path)) as db:
            return dict(db.execute("SELECT field,value FROM bale_state WHERE session=?", (key,)))

    def update(self, key: str, fields: dict[str, str]) -> None:
        with closing(sqlite3.connect(self.path)) as db, db:
            db.executemany(
                "INSERT OR REPLACE INTO bale_state VALUES (?,?,?)",
                [(key, k, v) for k, v in fields.items()],
            )

    def clear(self, key: str) -> None:
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DELETE FROM bale_state WHERE session=?", (key,))


class RedisStorage:
    """Caller-owned synchronous Redis client. Hash fields update atomically."""

    def __init__(self, client: Any) -> None:
        self.client = client

    def read(self, key: str) -> dict[str, str]:
        def text(x: str | bytes) -> str:
            return x.decode() if isinstance(x, bytes) else x

        return {text(k): text(v) for k, v in self.client.hgetall(key).items()}

    def update(self, key: str, fields: dict[str, str]) -> None:
        if fields:
            self.client.hset(key, mapping=fields)

    def clear(self, key: str) -> None:
        self.client.delete(key)


@dataclass(frozen=True)
class State:
    storage: Storage
    key: str

    @classmethod
    def for_update(cls, storage: Storage, namespace: str, update: Update) -> State:
        msg = update.effective_message
        user = update.effective_user
        chat = msg.chat_id if msg else None
        thread = msg.message_thread_id if msg else None
        if chat is None and user is None:
            raise ValueError("Missing chat and sender")
        return cls(storage, f"bale:{namespace}:{chat}:{thread}:{user.id if user else None}")

    def get_state(self) -> str | None:
        return self.storage.read(self.key).get("state")

    def get_data(self) -> dict[str, Any]:
        return {
            k[2:]: json.loads(v)
            for k, v in self.storage.read(self.key).items()
            if k.startswith("d:")
        }

    def set_state(self, name: str, /, **data: Any) -> None:
        """Atomically change the step and merge JSON data."""
        self.storage.update(self.key, {"state": name, **self._encode(data)})

    @staticmethod
    def _encode(data: dict[str, Any]) -> dict[str, str]:
        return {
            "d:" + k: json.dumps(v, ensure_ascii=False, allow_nan=False) for k, v in data.items()
        }

    def update_data(self, **data: Any) -> None:
        self.storage.update(self.key, self._encode(data))

    def clear(self) -> None:
        self.storage.clear(self.key)

    async def aget_state(self) -> str | None:
        return await asyncio.to_thread(self.get_state)

    async def aget_data(self) -> dict[str, Any]:
        return await asyncio.to_thread(self.get_data)

    async def aset_state(self, name: str, /, **data: Any) -> None:
        await asyncio.to_thread(self.set_state, name, **data)

    async def aupdate_data(self, **data: Any) -> None:
        await asyncio.to_thread(self.update_data, **data)

    async def aclear(self) -> None:
        await asyncio.to_thread(self.clear)
