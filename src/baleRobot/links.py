"""Bale links following https://docs.bale.ai/links."""

import base64
import re
from urllib.parse import quote, urlencode


def _name(value: str) -> str:
    value = value.removeprefix("@")
    if not re.fullmatch(r"[A-Za-z0-9_]+", value):
        raise ValueError("Invalid public name")
    return value


def encode_payload(value: str) -> str:
    return base64.urlsafe_b64encode(value.encode()).rstrip(b"=").decode()


def decode_payload(value: str) -> str:
    return base64.b64decode(value + "=" * (-len(value) % 4), altchars=b"-_", validate=True).decode()


def bot_link(username: str) -> str:
    return "https://ble.ir/" + _name(username)


def start_link(username: str, payload: str, *, encode: bool = False) -> str:
    value = encode_payload(payload) if encode else payload
    return bot_link(username) + "?start=" + quote(value, safe="")


def group_link(username: str) -> str:
    return bot_link(username) + "?startgroup"


def message_link(chat: str | int, message_id: int, date: int) -> str:
    base = bot_link(chat) if isinstance(chat, str) else f"https://ble.ir/post/{chat}"
    return f"{base}/{message_id}/{date}"


def invite_link(token: str) -> str:
    if not token or token in (".", ".."):
        raise ValueError("Invalid invite token")
    return "https://ble.ir/join/" + quote(token, safe="")


def mini_app_link(
    username: str,
    payload: str | None = None,
    *,
    short_name: str | None = None,
    mode: str | None = None,
) -> str:
    base = bot_link(username)
    if short_name is not None:
        base += "/" + _name(short_name)
    if mode is not None and (mode not in ("compact", "fullscreen") or short_name):
        raise ValueError("Use compact or fullscreen with the main Mini App")
    query = "?startapp"
    if payload is not None:
        query += "=" + quote(payload, safe="")
    if mode:
        query += "&mode=" + mode
    return base + query


def share_link(url: str, text: str = "") -> str:
    return "https://ble.ir/share?" + urlencode({"url": url, "text": text}, quote_via=quote)
