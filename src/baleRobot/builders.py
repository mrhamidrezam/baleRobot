"""Fluent keyboard and album construction, callback encoding and long text."""

from __future__ import annotations

from typing import Any
from urllib.parse import quote, unquote

from .types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    InputMediaVideo,
    KeyboardButton,
    ReplyKeyboardMarkup,
)


class CallbackData:
    """Encode string fields with an explicit namespace and field order."""

    def __init__(self, prefix: str, *fields: str, max_bytes: int = 64) -> None:
        if not prefix or ":" in prefix or len(set(fields)) != len(fields):
            raise ValueError("Use a nonempty prefix without ':' and distinct fields")
        self.prefix = prefix
        self.fields = fields
        self.max_bytes = max_bytes

    def pack(self, **values: str | int) -> str:
        if set(values) != set(self.fields):
            raise ValueError("Unexpected callback fields")
        data = ":".join([self.prefix, *(quote(str(values[k]), safe="") for k in self.fields)])
        if len(data.encode()) > self.max_bytes:
            raise ValueError("Callback data too long")
        return data

    def unpack(self, data: str) -> dict[str, str]:
        prefix, *parts = data.split(":")
        if prefix != self.prefix or len(parts) != len(self.fields):
            raise ValueError("Invalid callback")
        result = dict(zip(self.fields, (unquote(x, errors="strict") for x in parts), strict=True))
        if self.pack(**result) != data:
            raise ValueError("Invalid encoding")
        return result


def _rows(items: list[Any], width: int) -> list[list[Any]]:
    if width < 1:
        raise ValueError("Expected a positive width")
    return [items[i : i + width] for i in range(0, len(items), width)]


class InlineKeyboardBuilder:
    def __init__(self) -> None:
        self.rows: list[list[InlineKeyboardButton]] = []

    def row(self, *buttons: InlineKeyboardButton) -> InlineKeyboardBuilder:
        if buttons:
            self.rows.append(list(buttons))
        return self

    def button(self, text: str, **kwargs: Any) -> InlineKeyboardBuilder:
        return self.row(InlineKeyboardButton(text, **kwargs))

    def adjust(self, width: int) -> InlineKeyboardBuilder:
        self.rows = _rows([b for row in self.rows for b in row], width)
        return self

    def build(self) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([row.copy() for row in self.rows])


class ReplyKeyboardBuilder:
    def __init__(self) -> None:
        self.rows: list[list[KeyboardButton | str]] = []

    def row(self, *buttons: KeyboardButton | str) -> ReplyKeyboardBuilder:
        if buttons:
            self.rows.append(list(buttons))
        return self

    def button(self, text: str, **kwargs: Any) -> ReplyKeyboardBuilder:
        return self.row(KeyboardButton(text, **kwargs))

    def adjust(self, width: int) -> ReplyKeyboardBuilder:
        self.rows = _rows([b for row in self.rows for b in row], width)
        return self

    def build(self, **kwargs: Any) -> ReplyKeyboardMarkup:
        return ReplyKeyboardMarkup([row.copy() for row in self.rows], **kwargs)


class MediaGroupBuilder:
    def __init__(self) -> None:
        self.items: list[InputMediaPhoto | InputMediaVideo] = []

    def photo(self, media: Any, **kwargs: Any) -> MediaGroupBuilder:
        self.items.append(InputMediaPhoto(media, **kwargs))
        return self

    def video(self, media: Any, **kwargs: Any) -> MediaGroupBuilder:
        self.items.append(InputMediaVideo(media, **kwargs))
        return self

    def build(self) -> list[InputMediaPhoto | InputMediaVideo]:
        if not self.items:
            raise ValueError("Empty album")
        return self.items.copy()


def split_text(text: str, limit: int = 4096) -> list[str]:
    """Lossless plain-text splitting, preferring line and word boundaries."""
    if limit < 1:
        raise ValueError("Expected a positive limit")
    parts = []
    start = 0
    while len(text) - start > limit:
        end = start + limit
        boundary = text.rfind("\n", start, end)
        if boundary < 0:
            boundary = text.rfind(" ", start, end)
        if boundary >= start:
            end = boundary + 1
        parts.append(text[start:end])
        start = end
    if start < len(text):
        parts.append(text[start:])
    return parts
