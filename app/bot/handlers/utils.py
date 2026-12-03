from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey

from app.core.locales import Translator
from app.bot.keyboards.reply_keyboards import get_keyboard_by_data
from app.bot.handlers.states import Registration
from app.database.models import User


async def show_main_menu(message: Message, state: FSMContext,
                         user: User, i18n: Translator):
    btn_data = i18n.get("buttons.main_menu")
    await message.answer(
        i18n.get("messages.main_menu"),
        reply_markup=get_keyboard_by_data(btn_data.values())
    )
    await state.set_state(Registration.main_menu)


async def set_user_state(state, new_state, bot_id, user_id):
    target_key = StorageKey(
        bot_id=bot_id, chat_id=user_id, user_id=user_id
    )
    await state.storage.set_state(target_key, new_state)
