from aiogram import F, Router
from aiogram.types import CallbackQuery

from app.core.locales import Translator
from app.database.models import User
from .utils import get_reason_mapper, send_report


router = Router()


@router.callback_query(F.data.startswith("report:"))
async def handle_report_reason(callback: CallbackQuery,
                               i18n: Translator, user: User):
    _, reason_code, room_id = callback.data.split(":")

    reason_mapper = get_reason_mapper(i18n)
    reason_name = reason_mapper.get(reason_code)

    await send_report(room_id, user.telegram_id, reason_code)

    await callback.answer(i18n.get("messages.report.success"))
    await callback.message.edit_text(
        f"{i18n.get('messages.report.reason')}: {reason_name}"
    )


# fixme: возможность отправки больше одной жалобы
