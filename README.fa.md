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

کتابخانه‌ی کامل، سریع و تایپ‌شده‌ی پایتون برای **API بازو** (ربات‌ساز پیام‌رسان بله).

> 🌐 **مستندات تعاملی و راهنمای کامل:** [mrhamidrezam.github.io/baleRobot](https://mrhamidrezam.github.io/baleRobot/)

این کتابخانه بر پایه‌ی [مستندات رسمی بازو](https://docs.bale.ai/) نوشته شده و **۷۲ متد مستند بازو** را پوشش می‌دهد — از ارسال پیام و رسانه تا مدیریت گروه، استیکر، پرداخت کیف‌پول بله، وب‌هوک و دریافت آپدیت‌ها؛ به‌علاوه‌ی متدهای **اختصاصی بله** که در کتابخانه‌های تلگرام وجود ندارند (`askReview` و `inquireTransaction`).

</div>

## نصب

```bash
python -m pip install baleRobot
```

> نیازمند پایتون ۳.۱۰ به بالا و کتابخانه `httpx` است.

## انتخاب موتور اتصال در ۰٫۴٫۰

نصب عادی از HTTPX استفاده می‌کند. برای استفاده از اتصال‌های aiohttp دستور زیر را اجرا کنید. نصب افزونه به‌تنهایی تنظیم پیش‌فرض را تغییر نمی‌دهد.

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

پارامتر `backend="aiohttp"` برای Bot، هر دو کلاینت بازو و هر دو کلاینت سفیر است. HTTPX همچنان برای ساخت درخواست و خواندن پاسخ نصب می‌شود. از یک کلاینت برای کل برنامه استفاده کنید و این گزینه را با `transport` یا `httpx_client` ترکیب نکنید.

[مقایسهٔ چهار کتابخانه](https://mrhamidrezam.github.io/baleRobot/comparison.html) · [قالب‌بندی بله](https://docs.bale.ai/markdown-formatting)

در ۰٫۴٫۰، `bold` و `italic` دیگر فاصلهٔ اضافه تولید نمی‌کنند. فاصلهٔ بین کلمات را در متن خودتان قرار دهید.

## ساخت اولین بازو با نسخهٔ ۰٫۳

توکن بازو را در متغیر محیطی `BALE_TOKEN` تنظیم کنید. کد زیر را در `hello.py` ذخیره کنید، با `python hello.py` اجرا کنید و برای بازو `/start` بفرستید. اگر وب‌هوک فعال است، ابتدا روش دریافت پیام را انتخاب کنید. وب‌هوک و polling را برای یک توکن هم‌زمان اجرا نکنید.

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

### امکانات جدید

- `Bot` به هندلرها `Context` می‌دهد. `Router` همچنان `Update` می‌دهد. برای دسترسی به میان‌برها از `client.bind(update)` استفاده کنید.
- با `filters` شرط‌ها را با `&`، `|` و `~` ترکیب کنید. اولین مسیر منطبق اجرا می‌شود. `include_router` برای جدا کردن بخش‌های پروژه است.
- در [فرم چندمرحله‌ای](https://github.com/mrhamidrezam/baleRobot/blob/main/examples/dialogue.py) وضعیت هر فرستنده در هر موضوع و گفتگو جدا ذخیره می‌شود. برای چند بازو در یک پایگاه داده، `namespace` جدا تعیین کنید.
- برای پاسخ طولانی از `send_long_message`، برای دانلود تدریجی از `stream_file` و برای نمایش وضعیت تایپ از `action` استفاده کنید.
- [راهنمای ابزارها، وب‌هوک و سفیر](https://mrhamidrezam.github.io/baleRobot/#framework) · [نمونه‌های اجرایی](https://github.com/mrhamidrezam/baleRobot/tree/main/examples)

## شروع سریع

### حالت همزمان (Sync)

```python
from baleRobot import BaleClient, InlineKeyboardMarkup

with BaleClient("TOKEN") as client:
    me = client.get_me()
    print(me.first_name, me.username)

    keyboard = InlineKeyboardMarkup.quick([
        [("درباره ما", "about"), "پشتیبانی"],
    ])
    client.send_message(123456789, "سلام!", reply_markup=keyboard)
```

### حالت ناهمگام (Async)

```python
import asyncio
from baleRobot import AsyncBaleClient, InlineKeyboardMarkup

async def main() -> None:
    async with AsyncBaleClient("TOKEN") as client:
        me = await client.get_me()
        await client.send_message(
            123456789,
            f"سلام {me.first_name}!",
            reply_markup=InlineKeyboardMarkup.quick([[("تماس", "contact")]]),
        )

asyncio.run(main())
```

### دریافت آپدیت‌ها (long polling)

```python
from baleRobot import AsyncBaleClient, Update, run_polling

client = AsyncBaleClient("TOKEN")

async def handle(update: Update) -> None:
    message = update.effective_message
    if message is None:
        return

    if update.callback_query is not None:
        # پاسخ به دکمه‌ی inline (حتی اگر پیامی نمی‌خواهید نشان دهید)
        await client.answer_callback_query(update.callback_query.id, text="دریافت شد")
        return

    if message.command == "start":
        await client.send_message(message.chat_id, "خوش آمدید!")
    elif message.text:
        await client.send_chat_action(message.chat_id, "typing")
        await client.send_message(message.chat_id, f"گفتید: {message.text}")

await run_polling(client, handle, skip_pending=True)
```

> در کد همزمان از `run_polling_sync(client, handler)` با کلاینت `BaleClient` استفاده کنید.

## ارسال فایل و رسانه

```python
from pathlib import Path
from baleRobot import InputFile, InputMediaPhoto

# file_id، URL، مسیر فایل، bytes یا InputFile — همه پشتیبانی می‌شوند
await client.send_photo(chat_id, "AgACAgIAAxkBAAI...")
await client.send_photo(chat_id, "https://example.com/pic.jpg", caption="از اینترنت")
await client.send_document(chat_id, Path("report.pdf"))
await client.send_voice(chat_id, InputFile("note.ogg"))

# آلبوم (فایل‌های محلی به صورت خودکار با مکانیزم attach:// آپلود می‌شوند)
await client.send_media_group(chat_id, [
    InputMediaPhoto(Path("1.jpg"), caption="آلبوم"),
    InputMediaPhoto(Path("2.jpg")),
])

# دانلود فایل (لینک دانلود یک ساعت اعتبار دارد)
info = await client.get_file(file_id)
content = await client.download_file(info, destination="file.bin")
```

## قالب‌بندی متن (قواعد Markdown بله)

```python
from baleRobot import bold, italic, link, inline_note

text = f"{bold('سلام')}، شما {link('اینجا', 'https://ble.ir')} هستید {italic('همین حالا')}"
await client.send_message(chat_id, text)

# نمایش آنی:  ```[متن]توضیحات```
await client.send_message(chat_id, inline_note("نکته", "توضیح تکمیلی زیر متن"))
```

## صفحه‌کلید

```python
from baleRobot import (
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    KeyboardButton,
)

inline = InlineKeyboardMarkup.quick([
    ["دکمه‌ی ساده", ("برچسب‌دار", "cb:1")],
    [{"text": "مینی‌اپ", "web_app": {"url": "https://example.com/app"}}],
])

reply = ReplyKeyboardMarkup.quick(
    [[KeyboardButton("ارسال شماره", request_contact=True)], ["منو"]],
    resize_keyboard=True,
)

await client.send_message(chat_id, "لطفاً انتخاب کنید", reply_markup=inline)
await client.send_message(chat_id, "ممنون!", reply_markup=ReplyKeyboardRemove())
```

## مدیریت گروه و اعضا

```python
member = await client.get_chat_member(chat_id, user_id)
if member.status == "administrator":
    print("مدیر است؛ می‌تواند اعضا را محدود کند:", member.can_restrict_members)

await client.ban_chat_member(chat_id, user_id)
await client.unban_chat_member(chat_id, user_id, only_if_banned=True)
await client.promote_chat_member(chat_id, user_id, can_delete_messages=True)
await client.pin_chat_message(chat_id, message_id)
await client.set_chat_title(chat_id, "عنوان جدید")
```

## پرداخت کیف‌پول بله

```python
from baleRobot import LabeledPrice

await client.send_invoice(
    chat_id=chat_id,
    title="اشتراک ویژه",
    description="یک ماه دسترسی کامل",
    payload="order-42",              # در SuccessfulPayment برمی‌گردد
    provider_token="WALLET-...",     # از @botfather (تست: WALLET-TEST-1111111111111111)
    prices=[LabeledPrice("اشتراک", 150_000)],  # مبالغ به ریال و عدد صحیح
)

# پاسخ به بررسی پیش از پرداخت (حداکثر ۱۰ ثانیه!)
if update.pre_checkout_query is not None:
    await client.answer_pre_checkout_query(update.pre_checkout_query.id, ok=True)

# استعلام وضعیت تراکنش (متد اختصاصی بله)
tx = await client.inquire_transaction("transaction-id")
print(tx.status, tx.amount)
```

## رضایت‌سنجی (متد اختصاصی بله)

```python
# بهترین زمان: بلافاصله پس از ارائه‌ی خدمت مفید
await client.ask_review(user_id, delay_seconds=30)
```

## API کسب‌وکاری (ارسال پیام انبوه)

برای ارسال پیام به کاربرانی که در جریان فعال گفتگو نیستند، از سهمیه‌ی مستقل و بالاتر API کسب‌وکاری استفاده کنید (نیازمند شارژ حساب از پنل کسب‌وکار بله):

```python
client = AsyncBaleClient("TOKEN", business=True)
await client.send_message(user_id, "خبرنامه‌ی هفتگی")
```

## مینی‌اپ: اعتبارسنجی initData در سمت سرور

```python
from baleRobot import InvalidInitData, validate_init_data

try:
    data = validate_init_data(init_data, token="TOKEN", max_age=86400)
    user_id = data.user.id
    print(data.query_id, data.start_param)
except InvalidInitData:
    ...  # درخواست را رد کنید
```

## وب‌هوک

```python
from fastapi import FastAPI, Request
from baleRobot import AsyncBaleClient, parse_update

app = FastAPI()
client = AsyncBaleClient("TOKEN")

@app.post("/webhook")
async def webhook(request: Request):
    update = parse_update(await request.json())
    message = update.effective_message
    if message is not None and message.text == "/ping":
        await client.send_message(message.chat_id, "pong")
    return {"ok": True}
```

## مدیریت خطاها

```python
import baleRobot

try:
    await client.send_message(chat_id, text)
except baleRobot.TooManyRequests as e:      # 429 — محدودیت نرخ ارسال
    print("چند ثانیه بعد دوباره تلاش کن:", e.retry_after)
except baleRobot.Forbidden as e:            # 403 — مثلاً بازو ادمین نیست
    print(e.description)
except baleRobot.APIError as e:             # هر خطای دیگر API
    print(e.error_code, e.description)
except baleRobot.NetworkError:              # مشکل اتصال
    print("خطای شبکه")
```

به صورت پیش‌فرض تلاش خودکار برای خطاهای موقت (429 و 5xx) فعال است؛ برای غیرفعال کردن: `BaleClient(token, auto_retry=False)`.

## راهنمای ۰٫۲٫۰

[مرجع جستجوپذیر ۷۲ متد](https://mrhamidrezam.github.io/baleRobot/#api-reference) · [مستندات بله](https://docs.bale.ai/)

اولین مسیر منطبق اجرا می‌شود. برای دکمه از `@router.callback("help")`، برای پیام خصوصی از `@router.message(chat_type="private")` و برای پیش‌پرداخت از `@router.event("pre_checkout_query")` استفاده کنید. در وب‌هوک `await router(parse_update(data))` و در حالت همگام `run_polling_sync(bot, router.dispatch_sync)` را فراخوانی کنید. توکن را در `BALE_TOKEN` بگذارید.

موضوع‌ها مخصوص گفتگوهای خصوصی‌اند. پس از فعال‌سازی با `set_my_settings(has_topics_enabled=True)`، شناسهٔ خروجی `create_forum_topic` را به صورت `message_thread_id` بفرستید. برای عکس پروفایل فقط فایل جدید با `Path` یا `InputFile` قابل ارسال است.

در `refund_transaction` مبلغ صفر یا حذف مبلغ به معنی برگشت کامل است. حداقل برگشت جزئی ۱۰۰۰ ریال است. برگشت و تسویه خودکار تکرار نمی‌شوند. پس از قطع ارتباط، به ترتیب از `inquire_transaction` و `inquire_settlement` با شناسه قبلی استفاده کنید. قبل از تسویه UUID یکتا را ذخیره کنید. زمان‌های گردش حساب به میلی‌ثانیه‌اند.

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

## فهرست کامل متدها

متدهای آزمایشی `get_sticker_set`، `invite_user` و `restrict_chat_member` خارج از فهرست رسمی‌اند. پشتیبانی سرور تضمین نشده است. `call` متد سفارشی را بدون تکرار خودکار ارسال می‌کند.

| دسته | متدها |
| --- | --- |
| تنظیمات و فرمان‌ها | `set_my_commands`, `get_my_commands`, `delete_my_commands`, `set_my_settings`, `set_my_name`, `get_my_name`, `set_my_description`, `get_my_description`, `set_my_short_description`, `get_my_short_description`, `set_my_profile_photo`, `remove_my_profile_photo` |
| موضوع‌ها | `create_forum_topic`, `edit_forum_topic`, `delete_forum_topic` |
| کیف پول | `refund_transaction`, `refund_star_payment`, `get_wallet_transactions`, `get_wallet_balance`, `settlement`, `inquire_settlement`, `set_daily_cashout` |
| اطلاعات بازو | `get_me` |
| پیام | `send_message`، `forward_message`، `copy_message`، `edit_message_text`، `edit_message_caption`، `edit_message_reply_markup`، `delete_message` |
| رسانه | `send_photo`، `send_audio`، `send_document`، `send_video`، `send_animation`، `send_voice`، `send_media_group`، `send_location`، `send_contact` |
| گفتگو | `send_chat_action`، `get_chat`، `get_chat_administrators`، `get_chat_members_count`، `get_chat_member`، `leave_chat`، `set_chat_title`، `set_chat_description`، `set_chat_photo`، `delete_chat_photo`، `create_chat_invite_link`، `revoke_chat_invite_link`، `export_chat_invite_link` |
| اعضا | `ban_chat_member`، `unban_chat_member`، `promote_chat_member` |
| سنجاق | `pin_chat_message`، `unpin_chat_message`، `unpin_all_chat_messages` |
| فایل | `get_file`، `download_file`، `file_url` |
| دکمه‌ی inline | `answer_callback_query` |
| اختصاصی بله | `ask_review`، `inquire_transaction` |
| استیکر | `send_sticker`, `upload_sticker_file`، `create_new_sticker_set`، `add_sticker_to_set` |
| پرداخت | `send_invoice`، `create_invoice_link`، `answer_pre_checkout_query` |
| آپدیت و وب‌هوک | `get_updates`، `set_webhook`، `delete_webhook`، `get_webhook_info` |

پارامترهای اضافه از طریق `**kwargs` عیناً ارسال می‌شوند. پذیرش آن‌ها به سرور بله بستگی دارد.

## اجرای تست‌ها

```bash
pip install -e ".[test]"
pytest
```

## انتشار نسخه

انتشار در PyPI به صورت خودکار و با **Trusted Publishing** (OIDC) انجام می‌شود؛ کافی است نسخه را در `src/baleRobot/_version.py` بالا ببرید، نشان `vX.Y.Z` بزنید و یک Release در گیتهاب منتشر کنید.

## لایسنس

[MIT](https://github.com/mrhamidrezam/baleRobot/blob/main/LICENSE) © Hamidreza (mrhamidrezam)
