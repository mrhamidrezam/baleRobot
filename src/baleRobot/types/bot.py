"""Commands, profile settings and private chat topics."""

import re
from dataclasses import dataclass
from typing import Literal

from .._serializers import is_uploadable
from .base import BaleObject
from .input import FileSource


@dataclass
class BotCommand(BaleObject):
    command: str
    description: str

    def __post_init__(self) -> None:
        if not re.fullmatch(r"[a-zA-Z0-9_]{2,32}", self.command):
            raise ValueError("Expected 2–32 letters, digits or underscores without /")
        if not 1 <= len(self.description) <= 256:
            raise ValueError("Expected a description of 1–256 characters")


@dataclass
class BotName(BaleObject):
    name: str = ""


@dataclass
class BotDescription(BaleObject):
    description: str = ""


@dataclass
class BotShortDescription(BaleObject):
    short_description: str = ""


@dataclass
class ForumTopic(BaleObject):
    message_thread_id: int
    name: str


@dataclass
class ForumTopicCreated(BaleObject):
    """Service marker. The thread ID belongs to the enclosing message."""


@dataclass
class InputProfilePhotoStatic(BaleObject):
    photo: FileSource
    type: Literal["static"] = "static"

    def __post_init__(self) -> None:
        if self.type != "static" or not is_uploadable(self.photo):
            raise TypeError("Profile photos require a new upload. Use Path, InputFile or bytes.")
