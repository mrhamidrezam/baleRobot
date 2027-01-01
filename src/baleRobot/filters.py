"""Composable synchronous predicates. Use & | ~ with parentheses."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from .types import Update


@dataclass(frozen=True)
class Filter:
    predicate: Callable[[Update], bool]

    def __call__(self, update: Update) -> bool:
        return self.predicate(update)

    def __and__(self, other: Filter) -> Filter:
        return Filter(lambda u: self(u) and other(u))

    def __or__(self, other: Filter) -> Filter:
        return Filter(lambda u: self(u) or other(u))

    def __invert__(self) -> Filter:
        return Filter(lambda u: not self(u))


def event(*kinds: str) -> Filter:
    return Filter(lambda u: u.kind in kinds)


def user(*ids: int) -> Filter:
    return Filter(lambda u: u.effective_user is not None and u.effective_user.id in ids)


def chat(*ids: int) -> Filter:
    return Filter(lambda u: u.effective_message is not None and u.effective_message.chat_id in ids)


def content(*kinds: str) -> Filter:
    return Filter(lambda u: u.message is not None and u.message.content_type in kinds)


def chat_type(*types: str) -> Filter:
    def matches(u: Update) -> bool:
        m = u.effective_message
        return m is not None and m.chat is not None and m.chat.type in types

    return Filter(matches)


def text(value: str | None = None) -> Filter:
    return Filter(
        lambda u: (
            u.message is not None
            and u.message.text is not None
            and (value is None or u.message.text == value)
        )
    )


def regex(pattern: str, flags: int = 0) -> Filter:
    compiled = re.compile(pattern, flags)

    def matches(u: Update) -> bool:
        m = u.message
        return bool(m and (m.text or m.caption) and compiled.search(m.text or m.caption or ""))

    return Filter(matches)


def callback(prefix: str = "") -> Filter:
    return Filter(
        lambda u: (
            u.callback_query is not None
            and u.callback_query.data is not None
            and u.callback_query.data.startswith(prefix)
        )
    )


def command(*names: str, username: str | None = None) -> Filter:
    allowed = {n.removeprefix("/") for n in names}
    if not allowed or any(not n or "@" in n or any(c.isspace() for c in n) for n in allowed):
        raise ValueError("Expected command names")
    bot = username.lstrip("@").casefold() if username else None

    def matches(u: Update) -> bool:
        m = u.message
        if not m or not m.text or m.command not in allowed:
            return False
        _, sep, target = m.text.split(maxsplit=1)[0].partition("@")
        return not sep or target.casefold() == bot

    return Filter(matches)


private = chat_type("private")
group = chat_type("group", "supergroup")
channel = chat_type("channel")
reply = Filter(lambda u: bool(u.message and u.message.reply_to_message))
forwarded = Filter(
    lambda u: bool(
        u.message
        and (
            u.message.forward_date is not None
            or u.message.forward_from
            or u.message.forward_from_chat
        )
    )
)
new_member = Filter(lambda u: bool(u.message and u.message.new_chat_members))
left_member = Filter(lambda u: bool(u.message and u.message.left_chat_member))
media = content("photo", "video", "document", "audio", "animation", "voice", "sticker")
payment = content("successful_payment")
number = regex(r"^\d+$")
caption = Filter(lambda u: bool(u.message and u.message.caption))
album = Filter(lambda u: bool(u.message and u.message.media_group_id))
