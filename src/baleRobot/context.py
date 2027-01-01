"""Explicit bot binding keeps credentials out of dataclass serialization."""

from __future__ import annotations

from typing import Any

from .types import Message, Update


class Context:
    """Actions use the calling client's sync/async convention."""

    def __init__(self, client: Any, event: Update | Message) -> None:
        self.client = client
        self.update = event if isinstance(event, Update) else Update(message=event)

    @property
    def message(self) -> Message:
        m = self.update.effective_message
        if m is None:
            raise ValueError("No message in this update")
        return m

    @property
    def chat_id(self) -> int:
        chat = self.message.chat_id
        if chat is None:
            raise ValueError("Missing chat")
        return chat

    def answer(self, text: str, **kwargs: Any) -> Any:
        kwargs.setdefault("message_thread_id", self.message.message_thread_id)
        return self.client.send_message(self.chat_id, text, **kwargs)

    def reply(self, text: str, **kwargs: Any) -> Any:
        return self.answer(text, reply_to_message_id=self.message.message_id, **kwargs)

    def reply_media(self, kind: str, file: Any, **kwargs: Any) -> Any:
        if kind not in {"photo", "audio", "document", "animation", "voice", "video"}:
            raise ValueError("Unsupported reply media")
        kwargs.setdefault("message_thread_id", self.message.message_thread_id)
        return getattr(self.client, "send_" + kind)(
            self.chat_id, file, reply_to_message_id=self.message.message_id, **kwargs
        )

    def edit(self, text: str, **kwargs: Any) -> Any:
        return self.client.edit_message_text(self.chat_id, self.message.message_id, text, **kwargs)

    def edit_caption(self, caption: str, **kwargs: Any) -> Any:
        return self.client.edit_message_caption(
            self.chat_id, self.message.message_id, caption=caption, **kwargs
        )

    def edit_markup(self, markup: Any) -> Any:
        return self.client.edit_message_reply_markup(
            self.chat_id, self.message.message_id, reply_markup=markup
        )

    def delete(self) -> Any:
        return self.client.delete_message(self.chat_id, self.message.message_id)

    def pin(self) -> Any:
        return self.client.pin_chat_message(self.chat_id, self.message.message_id)

    def unpin(self) -> Any:
        return self.client.unpin_chat_message(self.chat_id, self.message.message_id)

    def forward(self, to: int | str) -> Any:
        return self.client.forward_message(to, self.chat_id, self.message.message_id)

    def copy(self, to: int | str) -> Any:
        return self.client.copy_message(to, self.chat_id, self.message.message_id)

    def download(self, **kwargs: Any) -> Any:
        file_id = self.message.file_id
        if not file_id:
            raise ValueError("No downloadable media")
        return self.client.download_file(file_id, **kwargs)

    def answer_callback(self, **kwargs: Any) -> Any:
        query = self.update.callback_query
        if not query:
            raise ValueError("No callback query")
        return self.client.answer_callback_query(query.id, **kwargs)

    def checkout(self, ok: bool, **kwargs: Any) -> Any:
        query = self.update.pre_checkout_query
        if not query:
            raise ValueError("No checkout query")
        return self.client.answer_pre_checkout_query(query.id, ok, **kwargs)
