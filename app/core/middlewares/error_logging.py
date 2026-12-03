import logging
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import ErrorEvent

logger = logging.getLogger(__name__)


class ErrorLoggingMiddleware(BaseMiddleware):

    async def __call__(
        self,
        handler: Callable[[ErrorEvent, dict[str, Any]], Awaitable[Any]],
        event: ErrorEvent,
        data: dict[str, Any],
    ) -> Any:
        exception = event.exception
        user = data.get("event_from_user")

        logger.error(
            "Unhandled bot exception | user_id=%s | update_id=%s",
            getattr(user, "id", None),
            event.update.update_id,
            exc_info=(
                type(exception),
                exception,
                exception.__traceback__,
            ),
        )

        return None
