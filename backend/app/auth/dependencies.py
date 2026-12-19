"""FastAPI dependencies for Supabase JWT authentication."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from supabase import AsyncClient, acreate_client
from supabase.lib.client_options import AsyncClientOptions
from supabase_auth.errors import AuthApiError

from app.config import settings
from app.database.supabase import create_user_client
from app.database.users import ensure_user

_bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True, slots=True)
class CurrentUser:
    id: uuid.UUID
    email: str


def _unauthorized(detail: str = "Not authenticated") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_access_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> str:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthorized()

    token = credentials.credentials.strip()
    if not token:
        raise _unauthorized()

    return token


async def get_current_user(
    access_token: str = Depends(get_access_token),
) -> CurrentUser:
    client = await acreate_client(
        settings.supabase_url,
        settings.supabase_anon_key.get_secret_value(),
        options=AsyncClientOptions(
            auto_refresh_token=False,
            persist_session=False,
        ),
    )

    try:
        response = await client.auth.get_user(jwt=access_token)
    except AuthApiError as exc:
        raise _unauthorized("Invalid or expired token") from exc

    if response is None or response.user is None or not response.user.email:
        raise _unauthorized("Invalid or expired token")

    return CurrentUser(
        id=uuid.UUID(str(response.user.id)),
        email=response.user.email,
    )


async def get_registered_user(
    user: CurrentUser = Depends(get_current_user),
) -> CurrentUser:
    """The current user, with their `users` row created if this is their first request."""
    await ensure_user(user.id, user.email)
    return user


async def get_user_client(
    access_token: str = Depends(get_access_token),
) -> AsyncClient:
    """Supabase client acting as the caller, so RLS applies to every query."""
    return await create_user_client(access_token)
