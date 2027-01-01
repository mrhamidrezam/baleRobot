"""تست قواعد قالب‌بندی متن بله."""

from __future__ import annotations

from baleRobot import bold, escape_markdown, inline_note, italic, link


def test_bold_uses_single_stars() -> None:
    assert bold("متن") == "*متن*"


def test_italic_uses_single_underscores() -> None:
    assert italic("متن") == "_متن_"


def test_link_has_no_space_between_text_and_url() -> None:
    assert link("متن", "https://ble.ir") == "[متن](https://ble.ir)"


def test_inline_note_format() -> None:
    assert inline_note("متن", "توضیح") == "```[متن]توضیح```"


def test_escape_markdown_escapes_specials() -> None:
    escaped = escape_markdown("تست * _ [ ]")
    assert "\\*" in escaped
    assert "\\_" in escaped
    assert "\\[" in escaped


def test_combined_formatting() -> None:
    text = f"{bold('سلام')} {link('لینک', 'https://ble.ir')}"
    assert text == "*سلام* [لینک](https://ble.ir)"


def test_extended_markdown():
    from baleRobot import code, code_block, mention, send_link, task_item

    assert code("id") == "`id`"
    assert code_block("42") == "```\n42\n```"
    assert mention("علی", 10) == "[علی](uid:10)"
    assert send_link("شروع", "/start") == "[شروع](send:/start)"
    assert task_item("خرید") == "- [ ] خرید"
    assert task_item("خرید", done=True) == "- [x] خرید"


def test_miniapp_chat_context():
    from baleRobot import WebAppInitData

    data = {"chat_instance": "12345678901234", "chat_type": "group"}
    assert WebAppInitData.from_dict(data).to_dict() == data
