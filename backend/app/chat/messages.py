"""AI SDK UI message shapes and conversion to and from stored rows."""

import re
import uuid
from typing import Any, Literal

from pydantic import BaseModel, Field

TITLE_MAX_CHARS = 60


class UIMessage(BaseModel):
    """The AI SDK's `UIMessage`. Parts are kept as-is; only text parts are read."""

    id: str
    role: Literal["user", "assistant", "system"]
    parts: list[dict[str, Any]]


class ChatRequest(BaseModel):
    """Body sent by the AI SDK's `DefaultChatTransport`. Other fields are ignored."""

    id: uuid.UUID = Field(description="Thread id")
    messages: list[UIMessage] = Field(min_length=1)


def message_text(message: UIMessage) -> str:
    return "".join(
        part["text"]
        for part in message.parts
        if part.get("type") == "text" and isinstance(part.get("text"), str)
    ).strip()


def last_user_message(messages: list[UIMessage]) -> UIMessage | None:
    return next((m for m in reversed(messages) if m.role == "user"), None)


def message_uuid(message_id: str) -> uuid.UUID:
    """Keep the client's id when it is a UUID so a regenerate finds the stored message."""
    try:
        return uuid.UUID(message_id)
    except ValueError:
        return uuid.uuid4()


def thread_title(text: str) -> str:
    title = re.sub(r"\s+", " ", text).strip()
    if len(title) <= TITLE_MAX_CHARS:
        return title
    return title[: TITLE_MAX_CHARS - 1].rstrip() + "…"


def to_ui_message(row: dict[str, Any]) -> UIMessage:
    parts = row["parts"] or [{"type": "text", "text": row["content"] or ""}]
    return UIMessage(id=str(row["id"]), role=row["role"], parts=parts)
