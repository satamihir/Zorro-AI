"""Server-sent events in the AI SDK's UI message stream format (protocol v1)."""

import asyncio
import json
import re
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Any

import anyio
import structlog
from postgrest import APIError

STREAM_HEADERS = {
    "x-vercel-ai-ui-message-stream": "v1",
    "cache-control": "no-cache",
    # Stops proxies (e.g. Railway's) from buffering the stream into one chunk.
    "x-accel-buffering": "no",
}
WORD_DELAY_SECONDS = 0.03

_log = structlog.get_logger()


def sse(event: dict[str, Any] | str) -> str:
    data = event if isinstance(event, str) else json.dumps(event)
    return f"data: {data}\n\n"


def stub_reply(user_text: str) -> str:
    return (
        "This is a placeholder reply; real answers from the filings come in a later phase. "
        f'You said: "{user_text}"'
    )


async def stream_text(
    message_id: uuid.UUID,
    text: str,
    save: Callable[[str], Awaitable[None]],
) -> AsyncIterator[str]:
    """Stream `text` word by word and save the turn with what was actually sent.

    A full reply is saved before `finish`, so if saving fails the client gets an
    `error` event instead of a reply that silently disappears on reload. If the
    client stops early (Stop button, closed tab), the server cancels this generator
    and the words already sent are saved, matching what stays on the user's screen.
    """
    part_id = "text-0"
    streamed: list[str] = []
    try:
        yield sse({"type": "start", "messageId": str(message_id)})
        yield sse({"type": "text-start", "id": part_id})
        for chunk in re.findall(r"\S+\s*", text):
            # Counted before yielding: once yielded, the server has it to send.
            streamed.append(chunk)
            yield sse({"type": "text-delta", "id": part_id, "delta": chunk})
            await asyncio.sleep(WORD_DELAY_SECONDS)
        yield sse({"type": "text-end", "id": part_id})
    except (asyncio.CancelledError, GeneratorExit):
        await _save(save, "".join(streamed), message_id)
        raise

    if await _save(save, text, message_id):
        yield sse({"type": "finish"})
    else:
        yield sse(
            {
                "type": "error",
                "errorText": "The reply could not be saved. Please try again.",
            }
        )
    yield sse("[DONE]")


async def _save(
    save: Callable[[str], Awaitable[None]], text: str, message_id: uuid.UUID
) -> bool:
    # Shielded: when the client disconnects, the server keeps cancelling this
    # task, which would otherwise abort the save halfway through.
    with anyio.CancelScope(shield=True):
        try:
            await save(text)
        except APIError:
            _log.exception("chat_turn_save_failed", message_id=str(message_id))
            return False
    return True
