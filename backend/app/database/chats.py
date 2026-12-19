"""Chat thread and message queries.

Every function takes the user-scoped client, so RLS limits each query to the
caller's own threads. Another user's thread simply isn't found.
"""

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from postgrest import ReturnMethod
from supabase import AsyncClient

DEFAULT_TITLE = "New chat"
_THREAD_COLUMNS = "id,title,created_at,updated_at"


@dataclass(frozen=True, slots=True)
class NewMessage:
    id: uuid.UUID
    role: str
    content: str
    parts: list[dict[str, Any]]


async def list_threads(client: AsyncClient) -> list[dict[str, Any]]:
    response = await (
        client.table("chat_threads")
        .select(_THREAD_COLUMNS)
        .order("updated_at", desc=True)
        .execute()
    )
    return response.data


async def create_thread(client: AsyncClient, user_id: uuid.UUID) -> dict[str, Any]:
    response = await (
        client.table("chat_threads")
        .insert(
            {"id": str(uuid.uuid4()), "user_id": str(user_id), "title": DEFAULT_TITLE}
        )
        .execute()
    )
    return response.data[0]


async def get_thread(
    client: AsyncClient, thread_id: uuid.UUID
) -> dict[str, Any] | None:
    response = await (
        client.table("chat_threads")
        .select(_THREAD_COLUMNS)
        .eq("id", str(thread_id))
        .limit(1)
        .execute()
    )
    return response.data[0] if response.data else None


async def list_messages(
    client: AsyncClient, thread_id: uuid.UUID
) -> list[dict[str, Any]]:
    response = await (
        client.table("chat_messages")
        .select("id,role,content,parts,sequence")
        .eq("thread_id", str(thread_id))
        .order("sequence")
        .execute()
    )
    return response.data


async def save_turn(
    client: AsyncClient,
    thread_id: uuid.UUID,
    user_message: NewMessage,
    assistant_message: NewMessage | None,
    title: str | None,
) -> None:
    """Store one user message and its reply, then bump the thread.

    If the user message is already stored, this is a regenerate: the old reply
    (everything after that message) is replaced instead of saving the question twice.
    `assistant_message` is None when the reply was stopped before any text arrived.
    """
    reply = [assistant_message] if assistant_message is not None else []
    existing = await _find_message(client, thread_id, user_message.id)
    if existing is None:
        new_messages = [user_message, *reply]
    else:
        await _delete_messages_after(client, thread_id, existing["sequence"])
        new_messages = reply

    sequence = await _next_sequence(client, thread_id)
    rows = [
        {
            "id": str(message.id),
            "thread_id": str(thread_id),
            "role": message.role,
            "content": message.content,
            "parts": message.parts,
            "sequence": sequence + offset,
        }
        for offset, message in enumerate(new_messages)
    ]
    if rows:
        await (
            client.table("chat_messages")
            .insert(rows, returning=ReturnMethod.minimal)
            .execute()
        )

    # `updated_at` has no database trigger, so it is set here; it orders the sidebar.
    values: dict[str, str] = {"updated_at": datetime.now(UTC).isoformat()}
    if title is not None:
        values["title"] = title
    await (
        client.table("chat_threads")
        .update(values, returning=ReturnMethod.minimal)
        .eq("id", str(thread_id))
        .execute()
    )


async def _find_message(
    client: AsyncClient, thread_id: uuid.UUID, message_id: uuid.UUID
) -> dict[str, Any] | None:
    response = await (
        client.table("chat_messages")
        .select("id,sequence")
        .eq("thread_id", str(thread_id))
        .eq("id", str(message_id))
        .limit(1)
        .execute()
    )
    return response.data[0] if response.data else None


async def _delete_messages_after(
    client: AsyncClient, thread_id: uuid.UUID, sequence: int
) -> None:
    await (
        client.table("chat_messages")
        .delete(returning=ReturnMethod.minimal)
        .eq("thread_id", str(thread_id))
        .gt("sequence", sequence)
        .execute()
    )


async def _next_sequence(client: AsyncClient, thread_id: uuid.UUID) -> int:
    response = await (
        client.table("chat_messages")
        .select("sequence")
        .eq("thread_id", str(thread_id))
        .order("sequence", desc=True)
        .limit(1)
        .execute()
    )
    return response.data[0]["sequence"] + 1 if response.data else 0
