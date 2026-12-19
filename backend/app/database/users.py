"""Mirror Supabase Auth users into `public.users`."""

import uuid

from postgrest import ReturnMethod

from app.database.supabase import get_service_role_client


async def ensure_user(user_id: uuid.UUID, email: str) -> None:
    """Insert the `users` row the first time a user is seen; later calls change nothing.

    Uses the service-role client because `users` has no insert policy, so the
    user's own token cannot create the row.
    """
    client = await get_service_role_client()
    await (
        client.table("users")
        .upsert(
            {"id": str(user_id), "email": email},
            on_conflict="id",
            ignore_duplicates=True,
            returning=ReturnMethod.minimal,
        )
        .execute()
    )
