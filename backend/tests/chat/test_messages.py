import uuid

from app.chat.messages import (
    UIMessage,
    last_user_message,
    message_text,
    message_uuid,
    thread_title,
    to_ui_message,
)


def _msg(role: str, *parts: dict) -> UIMessage:
    return UIMessage(id="m", role=role, parts=list(parts))


def test_message_text_joins_text_parts_only():
    message = _msg(
        "user",
        {"type": "step-start"},
        {"type": "text", "text": " Apple "},
        {"type": "text", "text": "revenue"},
    )
    assert message_text(message) == "Apple revenue"


def test_last_user_message_skips_trailing_assistant():
    first = _msg("user", {"type": "text", "text": "q"})
    assert (
        last_user_message([first, _msg("assistant", {"type": "text", "text": "a"})])
        is first
    )
    assert last_user_message([_msg("assistant")]) is None


def test_message_uuid_keeps_uuid_ids_only():
    known = uuid.uuid4()
    assert message_uuid(str(known)) == known
    assert isinstance(message_uuid("aBc123nanoid"), uuid.UUID)


def test_thread_title_collapses_whitespace_and_truncates():
    assert (
        thread_title("  What was\nApple's   revenue? ") == "What was Apple's revenue?"
    )
    long = thread_title("word " * 30)
    assert len(long) <= 60 and long.endswith("…")


def test_to_ui_message_falls_back_to_content():
    row = {"id": uuid.UUID(int=2), "role": "assistant", "content": "hi", "parts": None}
    assert to_ui_message(row).parts == [{"type": "text", "text": "hi"}]
