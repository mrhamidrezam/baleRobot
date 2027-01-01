"""کمک‌تابع‌های قالب‌بندی متن پیام مطابق قواعد بله.

مرجع: https://docs.bale.ai/markdown-formatting
برای قالب‌بندی از متن مطمئن استفاده کنید. مقدار ورودی به‌طور خودکار گریز داده نمی‌شود.

نمونه:

.. code-block:: python

    from baleRobot import bold, italic, link

    await client.send_message(
        chat_id, f"{bold('سلام')}، شما {link('اینجا', 'https://ble.ir')} هستید"
    )
"""

from __future__ import annotations

import re

__all__ = [
    "bold",
    "code",
    "code_block",
    "escape_markdown",
    "inline_note",
    "italic",
    "link",
    "mention",
    "send_link",
    "task_item",
]

_MARKDOWN_SPECIALS = re.compile(r"([_*`\[\]])")


def bold(text: str) -> str:
    """برجسته‌نویسی متن."""
    return f"*{text}*"


def italic(text: str) -> str:
    """کج/ایتالیک کردن متن (تأکید بر بخشی از متن)."""
    return f"_{text}_"


def link(text: str, url: str) -> str:
    """ساخت لینک قابل کلیک.

    Args:
        text: متنی که نمایش داده می‌شود.
        url: آدرس لینک (در بله یا هر سایت دیگر).
    """
    return f"[{text}]({url})"


def inline_note(text: str, description: str) -> str:
    """نمایش آنی: متن اصلی همراه با توضیح تکمیلی زیر آن.

    خروجی: `` ```[متن]توضیحات``` ``
    """
    return f"```[{text}]{description}```"


def escape_markdown(text: str) -> str:
    """گریز کاراکترهای ویژه‌ی قالب‌بندی متن.

    .. note::
        مستندات بازو قواعد گریز را به صورت رسمی توضیح نداده است؛ این تابع
        کاراکترهای ``*``، ``_``، `` ` ``، ``[`` و ``]`` را با باک‌اسلش می‌پوشاند
        تا به صورت متن ساده نمایش داده شوند.
    """
    return _MARKDOWN_SPECIALS.sub(r"\\\1", text)


def code(text: str) -> str:
    """Inline code, supported by Bale Web."""
    return f"`{text}`"


def code_block(text: str) -> str:
    """Multiline code block."""
    return f"```\n{text}\n```"


def mention(text: str, user_id: int) -> str:
    """Mention a user by numeric ID."""
    return link(text, f"uid:{user_id}")


def send_link(text: str, value: str) -> str:
    """Send a message to the bot when the user taps this link."""
    return link(text, f"send:{value}")


def task_item(text: str, *, done: bool = False) -> str:
    """One checkbox line. Interactive editing depends on client permissions."""
    return f"- [{'x' if done else ' '}] {text}"
