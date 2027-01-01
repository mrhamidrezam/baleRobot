<p align="center">
  <img src="https://raw.githubusercontent.com/mrhamidrezam/baleRobot/main/assets/banner.svg" alt="baleRobot — Complete Python SDK for the Bale Bot API" width="100%">
</p>

<div dir="rtl">

# baleRobot

[![PyPI version](https://img.shields.io/pypi/v/baleRobot.svg)](https://pypi.org/project/baleRobot/)
[![Docs](https://img.shields.io/badge/docs-GitHub_Pages-00c266.svg)](https://mrhamidrezam.github.io/baleRobot/)
[![Python versions](https://img.shields.io/pypi/pyversions/baleRobot.svg)](https://pypi.org/project/baleRobot/)
[![CI](https://github.com/mrhamidrezam/baleRobot/actions/workflows/ci.yml/badge.svg)](https://github.com/mrhamidrezam/baleRobot/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/mrhamidrezam/baleRobot/blob/main/LICENSE)

کتابخانه‌ی کامل و تایپ‌شده‌ی پایتون برای **API بازو** (ربات‌ساز پیام‌رسان بله) — هم نسخه‌ی همزمان و هم ناهمگام، با پوشش **۷۲ متد مرجع بازو**.

> 📄 نسخه‌ی فارسی این سند: [README.fa.md](https://github.com/mrhamidrezam/baleRobot/blob/main/README.fa.md)

</div>

## Features

- **Full API coverage** — every method in the official Bale Bot API docs:
  messages, media, chat administration, stickers, payments, webhooks, `getUpdates`, plus
  Bale-only methods (`askReview`, `inquireTransaction`) that Telegram libraries don't have.
- **Async-first, sync-friendly** — `AsyncBaleClient` (asyncio) and `BaleClient` (blocking)
  with identical, fully typed signatures.
- **Typed results** — responses are parsed into dataclasses (`Message`, `User`,
  `ChatFullInfo`, `ChatMember` hierarchy, `SuccessfulPayment`, `Transaction`, …).
- **Smart uploads** — pass a `file_id`, an `https` URL, a `pathlib.Path`, `bytes` or an
  `InputFile`; media groups automatically use the `attach://` mechanism.
- **Rate-limit aware** — `429` becomes `TooManyRequests` with `retry_after`; automatic,
  configurable retries for `429`/`5xx` and transient network errors.
- **Business API** — one flag (`business=True`) switches to
  `https://tapi.bale.ai/business/bot<token>/…` for bulk messaging with a separate quota.
- **Mini App server-side helpers** — validate `initData` (HMAC-SHA-256) exactly as the
  official docs describe.
- **PEP 561** — full `py.typed` type hints for excellent IDE completion.

## Installation

```bash
python -m pip install baleRobot
```

Requires Python 3.10+ and [`httpx`](https://www.python-httpx.org/).

## Optional aiohttp transport in 0.4.0

The default remains HTTPX. Install the extra and select the backend explicitly.

```bash
python -m pip install -U "baleRobot[aiohttp]"
```

```python
import asyncio
import os

from baleRobot import AsyncBaleClient


async def main() -> None:
    async with AsyncBaleClient(os.environ["BALE_TOKEN"], backend="aiohttp") as client:
        me = await client.get_me()
        print(me.username)


if __name__ == "__main__":
    asyncio.run(main())
```

Pass `backend="aiohttp"` to Bot, BaleClient, AsyncBaleClient, SafirClient or AsyncSafirClient. HTTPX still handles request construction and response parsing. Reuse a client for connection pooling. Do not combine this option with `transport` or `httpx_client`. The aiohttp backend maps connect, pool and read timeouts. It has no separate HTTPX write timeout.

[Four-library comparison](https://mrhamidrezam.github.io/baleRobot/comparison.html) · [Bale formatting rules](https://docs.bale.ai/markdown-formatting)

Migration from 0.3 — `bold` and `italic` no longer insert extra spaces. Add any word separators in your own string.

## Your first bot

Set the environment variable `BALE_TOKEN`, save this as `hello.py`, run `python hello.py` and send `/start` in Bale. Use one update source per token. Disable any existing webhook before polling.

```python
import os

from baleRobot import Bot, Context, filters

bot = Bot(os.environ["BALE_TOKEN"])


@bot.on_command("start", "help")
async def start(ctx: Context) -> None:
    await ctx.reply("سلام! یک پیام متنی بفرست.")


@bot.on_message(filters.private & filters.text())
async def echo(ctx: Context) -> None:
    await ctx.answer(ctx.message.text or "")


if __name__ == "__main__":
    bot.run()
```

### Framework tools

- `Bot` handlers receive a `Context`. Existing `Router` handlers still receive an `Update`. Use `bot.bind(update)` for reply, edit, pin, download, checkout and callback helpers.
- Combine synchronous filters with `&`, `|` and `~`. Pass additional async checks separately to `router.on`. The first match runs. Use `router.include_router(child)` for modular handlers. Middleware receives `(update, next_handler)` and can stop execution by returning early.
- [Persistent conversation example](https://github.com/mrhamidrezam/baleRobot/blob/main/examples/dialogue.py). Choose `MemoryStorage()`, `SQLiteStorage(path)` or `RedisStorage(sync_redis_client)`. Install Redis support with `python -m pip install "baleRobot[redis]"`. Use a distinct namespace per bot. State keys include chat, topic and sender. Use `aset_state`, `aget_data` and `aclear` for async handlers. State writes merge supplied JSON fields.
- Async polling supports `concurrency=4` across chats within each batch. The default is serial. For ASGI use `WebhookApp(router, path=private_path)` with HTTPS. Keep the path out of access logs. Unknown top-level fields are available as `update.unknown`.
- Pass `limiter=RateLimiter(8)` to pace calls. Use `send_long_message` for plain text, `stream_file` for chunked downloads and `action` to refresh typing status.
- Build layouts with `InlineKeyboardBuilder`, `ReplyKeyboardBuilder`, `MediaGroupBuilder` and `CallbackData`. See [Bale link formats](https://docs.bale.ai/links) for `links.start_link`, `links.mini_app_link` and `links.share_link`.
- [Safir v3](https://docs.bale.ai/safir) requires separate business credentials. Both `SafirClient` and `AsyncSafirClient` accept an access key and sender bot ID. Use `upload_file` or `send(phone_number, text=..., request_id=...)`. Persist the request ID before sending. The SDK does not retry Safir sends.

## Quick start

### Synchronous

```python
from baleRobot import BaleClient

with BaleClient("YOUR_TOKEN") as client:
    me = client.get_me()
    print(me.first_name, me.username)

    keyboard = InlineKeyboardMarkup.quick([
        [("درباره ما", "about"), "پشتیبانی"],
    ])
    client.send_message(123456789, "سلام!", reply_markup=keyboard)
```

### Asynchronous

```python
import asyncio
from baleRobot import AsyncBaleClient, InlineKeyboardMarkup

async def main() -> None:
    async with AsyncBaleClient("YOUR_TOKEN") as client:
        me = await client.get_me()
        await client.send_message(
            123456789,
            f"سلام {me.first_name}!",
            reply_markup=InlineKeyboardMarkup.quick([[("تماس", "contact")]]),
        )

asyncio.run(main())
```

### Receiving updates (long polling)

```python
from baleRobot import AsyncBaleClient, Update, run_polling

client = AsyncBaleClient("YOUR_TOKEN")

async def handle(update: Update) -> None:
    message = update.effective_message
    if message is None or not message.text:
        return

    if message.command == "start":
        await client.send_message(message.chat_id, "خوش آمدید!")
    elif update.callback_query is not None:
        await client.answer_callback_query(update.callback_query.id, text="دریافت شد")
    else:
        await client.send_chat_action(message.chat_id, "typing")
        await client.send_message(message.chat_id, f"گفتید: {message.text}")

await run_polling(client, handle, skip_pending=True)
```

> Use `run_polling_sync(client, handler)` with the synchronous `BaleClient`.

## Sending files

```python
from pathlib import Path
from baleRobot import InputFile, InputMediaPhoto, InputMediaVideo

# file_id / URL / path / bytes / InputFile — all work
await client.send_photo(chat_id, "AgACAgIAAxkBAAI...")
await client.send_photo(chat_id, "https://example.com/pic.jpg", caption="از اینترنت")
await client.send_document(chat_id, Path("report.pdf"))
await client.send_document(chat_id, InputFile.from_bytes(b"...", filename="note.txt"))

# albums (uploads are sent with the attach:// mechanism automatically)
await client.send_media_group(chat_id, [
    InputMediaPhoto(Path("1.jpg"), caption="آلبوم"),
    InputMediaPhoto(Path("2.jpg")),
])

# download a file (valid for ~1 hour)
info = await client.get_file(file_id)
content = await client.download_file(info)
```

## Formatting (Bale Markdown rules)

```python
from baleRobot import bold, italic, link, inline_note

text = f"{bold('سلام')}، شما {link('اینجا', 'https://ble.ir')} هستید {italic('همین حالا')}"
await client.send_message(chat_id, text)

# inline note:  ```[متن]توضیحات```
await client.send_message(chat_id, inline_note("نکته", "این یک توضیح تکمیلی است"))
```

## Payments (Bale wallet)

```python
from baleRobot import LabeledPrice

invoice = await client.send_invoice(
    chat_id=chat_id,
    title="اشتراک ویژه",
    description="یک ماه دسترسی کامل",
    payload="order-42",              # returned in SuccessfulPayment
    provider_token="WALLET-...",     # from @botfather (test: WALLET-TEST-1111111111111111)
    prices=[LabeledPrice("اشتراک", 150_000)],  # amounts are IRR (integer)
)

# answer pre-checkout within 10 seconds
if update.pre_checkout_query is not None:
    q = update.pre_checkout_query
    await client.answer_pre_checkout_query(q.id, ok=True)

# and inspect a transaction any time
tx = await client.inquire_transaction("transaction-id")
```

## Business (bulk) API

```python
client = AsyncBaleClient("YOUR_TOKEN", business=True)
await client.send_message(user_id, "خبرنامه‌ی هفتگی")  # /business/bot<token>/…
```

## Mini App initData validation (server side)

```python
from baleRobot import InvalidInitData, validate_init_data

try:
    data = validate_init_data(init_data, token="YOUR_TOKEN", max_age=86400)
    user_id = data.user.id
except InvalidInitData:
    ...  # reject the request
```

## Webhooks

```python
from fastapi import FastAPI, Request
from baleRobot import AsyncBaleClient, parse_update

app = FastAPI()
client = AsyncBaleClient("YOUR_TOKEN")

@app.post("/webhook")
async def webhook(request: Request):
    update = parse_update(await request.json())
    message = update.effective_message
    if message is not None and message.text == "/ping":
        await client.send_message(message.chat_id, "pong")
    return {"ok": True}
```

## Error handling

```python
import baleRobot

try:
    await client.send_message(chat_id, text)
except baleRobot.TooManyRequests as e:          # 429
    print("retry after", e.retry_after)
except baleRobot.Forbidden as e:                # 403 (e.g. bot is not admin)
    print(e.description)
except baleRobot.APIError as e:                 # any other API error
    print(e.error_code, e.description)
except baleRobot.NetworkError:                  # connectivity
    print("network problem")
```

Automatic retries are enabled by default (`auto_retry=True`, `max_retries=3`); disable them
if you prefer explicit handling.

## Routing and wallet operations in 0.2.0

[Search 72 Bot API methods](https://mrhamidrezam.github.io/baleRobot/#api-reference) · [Bale reference](https://docs.bale.ai/)

Set `BALE_TOKEN` before running the example. The first matching route handles each update. Register specific routes such as `@router.callback("help")` or `@router.event("pre_checkout_query")` before a fallback. Use `await router(parse_update(data))` in a webhook or `run_polling_sync(bot, router.dispatch_sync)` with synchronous handlers.

Enable private topics with `set_my_settings(has_topics_enabled=True)`. Pass the returned `message_thread_id` from `create_forum_topic` to subsequent sends. Profile photos require a fresh upload using `Path` or `InputFile`.

Refunds and settlements are never automatically retried by the SDK. Omitting the refund amount or sending zero requests a full refund. Partial refunds start at 1,000 rials. Persist a unique UUID before settlement. After an uncertain result, check `inquire_transaction` or `inquire_settlement` with the original ID. Wallet history takes paired millisecond timestamps.

```python
import asyncio
import os

from baleRobot import AsyncBaleClient, Router, Update, run_polling


async def main() -> None:
    async with AsyncBaleClient(os.environ["BALE_TOKEN"]) as bot:
        router = Router(username=(await bot.get_me()).username)

        @router.command("start")
        async def start(update: Update) -> None:
            msg = update.message
            if msg and msg.chat:
                await bot.send_message(
                    msg.chat.id, "سلام!", message_thread_id=msg.message_thread_id
                )

        await run_polling(bot, router)


if __name__ == "__main__":
    asyncio.run(main())
```

## API reference (all covered methods)

Experimental extensions `get_sticker_set`, `invite_user` and `restrict_chat_member` depend on server support and are outside the 72 documented methods. Use `call` for extensions without automatic retries.

| Group | Methods |
| --- | --- |
| Profile & commands | `set_my_commands`, `get_my_commands`, `delete_my_commands`, `set_my_settings`, `set_my_name`, `get_my_name`, `set_my_description`, `get_my_description`, `set_my_short_description`, `get_my_short_description`, `set_my_profile_photo`, `remove_my_profile_photo` |
| Topics | `create_forum_topic`, `edit_forum_topic`, `delete_forum_topic` |
| Wallet | `refund_transaction`, `refund_star_payment`, `get_wallet_transactions`, `get_wallet_balance`, `settlement`, `inquire_settlement`, `set_daily_cashout` |
| Bot info | `get_me` |
| Messages | `send_message`, `forward_message`, `copy_message`, `edit_message_text`, `edit_message_caption`, `edit_message_reply_markup`, `delete_message` |
| Media | `send_photo`, `send_audio`, `send_document`, `send_video`, `send_animation`, `send_voice`, `send_media_group`, `send_location`, `send_contact` |
| Chat | `send_chat_action`, `get_chat`, `get_chat_administrators`, `get_chat_members_count`, `get_chat_member`, `leave_chat`, `set_chat_title`, `set_chat_description`, `set_chat_photo`, `delete_chat_photo`, `create_chat_invite_link`, `revoke_chat_invite_link`, `export_chat_invite_link` |
| Members | `ban_chat_member`, `unban_chat_member`, `promote_chat_member` |
| Pins | `pin_chat_message`, `unpin_chat_message`, `unpin_all_chat_messages` |
| Files | `get_file`, `download_file`, `file_url` |
| Callbacks | `answer_callback_query` |
| Bale-only | `ask_review`, `inquire_transaction` |
| Stickers | `send_sticker`, `upload_sticker_file`, `create_new_sticker_set`, `add_sticker_to_set` |
| Payments | `send_invoice`, `create_invoice_link`, `answer_pre_checkout_query` |
| Updates & webhook | `get_updates`, `set_webhook`, `delete_webhook`, `get_webhook_info` |

Every method also accepts `**kwargs`, so any additional (or future) API parameter can be sent
without waiting for a library update.

## Running tests

```bash
pip install -e ".[test]"
pytest
```

## Publishing (maintainers)

Releases are published to PyPI automatically through **Trusted Publishing** (OIDC) when a
GitHub Release is published — see [`.github/workflows/publish.yml`](https://github.com/mrhamidrezam/baleRobot/blob/main/.github/workflows/publish.yml).
Bump `src/baleRobot/_version.py`, tag the commit as `vX.Y.Z`, then publish the release.

## License

[MIT](https://github.com/mrhamidrezam/baleRobot/blob/main/LICENSE) © Hamidreza (mrhamidrezam)
