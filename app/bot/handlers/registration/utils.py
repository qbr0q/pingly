from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from app.bot.handlers.states import Registration
from app.bot.keyboards import reply_keyboards
from app.core.enums.user import UserTopic, UserLanguage


async def show_interests_menu(message, state, user, i18n):
    search_topic, search_gender = get_search_info(user, i18n)
    await message.answer(
        i18n.get("messages.interests",
                 search_topic=search_topic, search_gender=search_gender),
        reply_markup=reply_keyboards.get_keyboard_by_path("buttons.interests")
    )
    await state.set_state(Registration.interests)


async def show_settings_menu(message, state, user, i18n):
    rb_gender = i18n.get("system.gender", only_title=True)
    interface_language = getattr(UserLanguage, user.interface_language.upper())
    search_language = getattr(UserLanguage, user.search_language.upper())
    gender = rb_gender.get(user.gender)

    await message.answer(
        i18n.get("messages.settings",
                 interface_language=interface_language,
                 search_language=search_language, gender=gender),
        reply_markup=reply_keyboards.get_keyboard_by_path("buttons.settings")
    )
    await state.set_state(Registration.settings)


def get_search_info(user, i18n):
    system_topics = i18n.get("buttons.topics", only_title=True)
    system_genders = i18n.get("system.search_gender", only_title=True)

    search_topic = system_topics[user.topic] \
        if user.topic else UserTopic.ALL
    search_gender = system_genders[user.search_gender] \
        if user.search_gender else i18n.get("system.search_gender.any")
    return search_topic, search_gender


def get_setting_key_mapper(i18n):
    return {v: k for k, v in i18n.get("buttons.settings", only_title=True).items()}
