from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey

from app.core.locales import Translator
from app.core.enums.user import UserLanguage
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


def get_system_map(i18n):
    system_topics = i18n.get("buttons.topics", only_title_reverse=True)
    system_search_gender = i18n.get("system.search_gender", only_title_reverse=True)
    system_gender = i18n.get("system.gender", only_title_reverse=True)
    system_languages = {i.value: i.name.lower() for i in UserLanguage}
    main_mapper = system_topics | system_search_gender | system_gender | system_languages
    return main_mapper


def update_user_data(user, i18n, value, field):
    system_map = get_system_map(i18n)
    if value in system_map:
        setattr(
            user, field, system_map.get(value)
        )
