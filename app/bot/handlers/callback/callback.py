from aiogram import F, Router
from aiogram.types import CallbackQuery


router = Router()


@router.callback_query(F.data.startswith("report:"))
async def handle_report_reason(callback: CallbackQuery):
    reason = callback.data.split(":", maxsplit=1)[1]

    await callback.answer("Жалоба отправлена")
    await callback.message.edit_text(f"Причина жалобы: {reason}")
