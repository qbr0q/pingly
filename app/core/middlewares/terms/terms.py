from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import Update

from app.core.locales import i18n
from app.core.legal import CURRENT_TERMS_VERSION
from .utils import get_terms_buttons


class TermsMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler,
        event: Update,
        data: dict[str, Any],
    ) -> Any:

        user = data.get("user")

        if user is None or user.interface_language is None:
            return await handler(event, data)

        accepted = (
            user.terms_accepted_at is not None
            and user.terms_version == CURRENT_TERMS_VERSION
        )

        if accepted:
            return await handler(event, data)

        callback = event.callback_query
        message = event.message

        if callback and callback.data == "terms:accept":
            return await handler(event, data)

        if callback:
            await callback.answer(
                i18n.get("messages.terms.must_accept_callback"),
                show_alert=True,
            )
        elif message:
            await message.answer(
                i18n.get("messages.terms.must_accept"),
                reply_markup=get_terms_buttons(i18n)
            )

        return None
