import asyncio
import json
import uuid

from postgrest import APIError

from app.chat.streaming import stream_text


def _collect(text: str, on_complete) -> list[dict | str]:
    async def run() -> list[str]:
        return [
            chunk async for chunk in stream_text(uuid.UUID(int=1), text, on_complete)
        ]

    events = []
    for chunk in asyncio.run(run()):
        assert chunk.startswith("data: ") and chunk.endswith("\n\n")
        data = chunk.removeprefix("data: ").removesuffix("\n\n")
        events.append(data if data == "[DONE]" else json.loads(data))
    return events


def test_streams_text_in_ai_sdk_order_and_saves_before_finish():
    saved = []

    async def save(text: str) -> None:
        saved.append(text)

    events = _collect("Hello there world", save)

    assert [e if e == "[DONE]" else e["type"] for e in events] == [
        "start",
        "text-start",
        "text-delta",
        "text-delta",
        "text-delta",
        "text-end",
        "finish",
        "[DONE]",
    ]
    assert events[0]["messageId"] == str(uuid.UUID(int=1))
    assert (
        "".join(
            e["delta"]
            for e in events
            if isinstance(e, dict) and e["type"] == "text-delta"
        )
        == "Hello there world"
    )
    assert saved == ["Hello there world"]


def test_save_failure_sends_error_instead_of_finish():
    async def save(text: str) -> None:
        raise APIError({"message": "boom"})

    events = _collect("Hi", save)

    types = [e if e == "[DONE]" else e["type"] for e in events]
    assert types[-2:] == ["error", "[DONE]"]
    assert "finish" not in types


def test_stopped_stream_saves_only_what_was_sent():
    saved = []

    async def save(text: str) -> None:
        saved.append(text)

    async def run() -> None:
        stream = stream_text(uuid.UUID(int=1), "one two three four", save)
        for _ in range(4):  # start, text-start, "one ", "two "
            await anext(stream)
        await stream.aclose()  # what the server does when the client stops

    asyncio.run(run())

    assert saved == ["one two "]
