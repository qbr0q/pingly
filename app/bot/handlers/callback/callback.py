from datetime import datetime

from aiogram import F, Router
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext

from app.bot.shemas.keyboards import InlineButtonDTO
from app.bot.keyboards import inline_keyboards
from app.bot.handlers.utils import show_main_menu
from app.core.locales import Translator
from app.core.legal import CURRENT_TERMS_VERSION
from app.core.enums.user import UserTopic
from app.core.services.queue import queue_service
from app.database.models import User
from app.services.room import room_manager
from app.services.user import user_client
from app.services.queue import queue_manager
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


@router.callback_query(F.data.startswith("profile:"))
async def handle_share_profile(callback: CallbackQuery,
                               i18n: Translator, user: User):
    _, action = callback.data.split(":")
    if action == "cancel":
        await callback.message.delete()
        await callback.answer()
    elif action == "confirm":
        receiver_ids = await room_manager.get_receiver_ids(callback.from_user.id)
        for chat_id in receiver_ids:
            receive_lang = await user_client.get_user_preference(
                chat_id,
                "interface_language",
            )
            await callback.message.bot.send_message(
                chat_id=chat_id,
                text=i18n.get("messages.profile.profile_link", lang=receive_lang),
                reply_markup=inline_keyboards.get_inline_keyboard([
                    InlineButtonDTO(
                        title=i18n.get(
                            "buttons.send_profile.title",
                            lang=receive_lang,
                        ),
                        url=f"tg://user?id={callback.from_user.id}",
                    )
                ])
            )
        await callback.message.bot.edit_message_text(
            chat_id=callback.from_user.id,
            message_id=callback.message.message_id,
            text=i18n.get("messages.profile.send_profile"),
            reply_markup=None
        )


@router.callback_query(F.data == "terms:accept")
async def accept_terms(callback: CallbackQuery, state: FSMContext,
                       i18n: Translator, user: User):
    user.terms_accepted_at = datetime.now()
    user.terms_version = CURRENT_TERMS_VERSION

    url_btn_data = i18n.get("system.buttons.terms.terms_url")
    await callback.message.edit_text(
        i18n.get("messages.terms.success"),
        reply_markup=inline_keyboards.get_keyboard_by_data(
            [url_btn_data]
        )
    )

    await show_main_menu(callback.message, state, user, i18n)


@router.callback_query(F.data == "queue:search_all")
async def process_search_timeout(callback: CallbackQuery, state: FSMContext,
                                 i18n: Translator, user: User):
    await queue_manager.remove_from_queue(
        user
    )
    await callback.message.edit_text(
        i18n.get("messages.search_timeout.search_all"),
        reply_markup=None
    )
    await queue_service.process_search(
        callback.message, state, user, i18n, UserTopic.ALL
    )
