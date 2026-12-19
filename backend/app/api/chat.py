"""Chat thread endpoints and the streaming chat endpoint."""

import uuid
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from supabase import AsyncClient

from app.auth.dependencies import CurrentUser, get_registered_user, get_user_client
from app.chat.messages import (
    ChatRequest,
    UIMessage,
    last_user_message,
    message_text,
    message_uuid,
    thread_title,
    to_ui_message,
)
from app.chat.streaming import STREAM_HEADERS, stream_text, stub_reply
from app.database import chats

router = APIRouter(tags=["chat"])


class Thread(BaseModel):
    id: uuid.UUID
    title: str
    created_at: datetime
    updated_at: datetime


async def _get_thread_or_404(
    client: AsyncClient, thread_id: uuid.UUID
) -> dict[str, Any]:
    # RLS hides other users' threads, so "not yours" and "doesn't exist" look the same.
    thread = await chats.get_thread(client, thread_id)
    if thread is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Thread not found"
        )
    return thread


@router.get("/threads")
async def list_threads(
    _user: CurrentUser = Depends(get_registered_user),
    client: AsyncClient = Depends(get_user_client),
) -> list[Thread]:
    return [Thread.model_validate(row) for row in await chats.list_threads(client)]


@router.post("/threads", status_code=status.HTTP_201_CREATED)
async def create_thread(
    user: CurrentUser = Depends(get_registered_user),
    client: AsyncClient = Depends(get_user_client),
) -> Thread:
    return Thread.model_validate(await chats.create_thread(client, user.id))


@router.get("/threads/{thread_id}/messages")
async def list_messages(
    thread_id: uuid.UUID,
    _user: CurrentUser = Depends(get_registered_user),
    client: AsyncClient = Depends(get_user_client),
) -> list[UIMessage]:
    await _get_thread_or_404(client, thread_id)
    return [to_ui_message(row) for row in await chats.list_messages(client, thread_id)]


@router.post("/chat/stream")
async def stream_chat(
    body: ChatRequest,
    _user: CurrentUser = Depends(get_registered_user),
    client: AsyncClient = Depends(get_user_client),
) -> StreamingResponse:
    thread = await _get_thread_or_404(client, body.id)

    question = last_user_message(body.messages)
    text = message_text(question) if question else ""
    if question is None or not text:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="The last user message has no text",
        )

    reply = stub_reply(text)
    user_message = chats.NewMessage(
        id=message_uuid(question.id),
        role="user",
        content=text,
        parts=question.parts,
    )
    assistant_id = uuid.uuid4()
    title = thread_title(text) if thread["title"] == chats.DEFAULT_TITLE else None

    async def save(streamed: str) -> None:
        # `streamed` is shorter than `reply` when the user pressed Stop.
        assistant_message = None
        if streamed.strip():
            assistant_message = chats.NewMessage(
                id=assistant_id,
                role="assistant",
                content=streamed,
                parts=[{"type": "text", "text": streamed}],
            )
        await chats.save_turn(client, body.id, user_message, assistant_message, title)

    return StreamingResponse(
        stream_text(assistant_id, reply, save),
        media_type="text/event-stream",
        headers=STREAM_HEADERS,
    )
