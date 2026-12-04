from aiogram import Router
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from sqlmodel.ext.asyncio.session import AsyncSession

from app.bot.handlers.states import Registration
from app.bot.handlers.registration.mapper import BTN_TO_LANG_MAP
from app.bot.handlers.registration.utils import show_interests_menu, \
    show_settings_menu, get_setting_key_mapper
from app.bot.handlers.utils import show_main_menu
from app.bot.keyboards.reply_keyboards import get_keyboard_by_path, get_keyboard_by_data
from app.core.enums.user import UserLanguage, UserGender
from app.core.locales import Translator
from app.core.services.room import room_service
from app.core.services.queue import queue_service
from app.core.middlewares.terms.utils import get_terms_buttons
from app.database.models import User
from app.services.queue import queue_manager
from app.services.user import user_client


router = Router()


@router.message(Registration.language_choice)
async def language_process(message: Message, state: FSMContext,
                           session: AsyncSession, i18n: Translator, user: User):
    db_lang = BTN_TO_LANG_MAP.get(message.text)
    user.interface_language = db_lang
    i18n.force_set_lang(db_lang)

    await session.commit()

    await message.answer(
        i18n.get("messages.terms.must_accept"),
        reply_markup=get_terms_buttons(i18n)
    )


@router.message(Registration.main_menu)
async def main_menu_process(message: Message, state: FSMContext,
                            user: User, i18n: Translator):
    buttons = i18n.get("buttons.main_menu", only_title=True)
    msg_text = message.text

    if msg_text == buttons.get("next"):
        await queue_service.process_search(message, state, user, i18n)
    elif msg_text == buttons.get("interests"):
        await show_interests_menu(message, state, user, i18n)
    elif msg_text == buttons.get("settings"):
        await show_settings_menu(message, state, user, i18n)


@router.message(Registration.waiting)
async def waiting_process(message: Message, state: FSMContext,
                          user: User, i18n: Translator):
    buttons = i18n.get("buttons.waiting", only_title=True)

    if message.text == buttons.get("cancel_search"):
        await queue_manager.remove_from_queue(
            user
        )
        await message.answer(
            i18n.get("messages.cancel_search"),
            reply_markup=get_keyboard_by_path("buttons.main_menu")
        )
        await state.set_state(Registration.main_menu)


@router.message(Registration.active_chat)
async def active_chat_process(message: Message, state: FSMContext,
                              user: User, i18n: Translator):
    await room_service.process_active_chat(
        message, state, user, i18n
    )


@router.message(Registration.interests)
async def interests_process(message: Message, state: FSMContext,
                            user: User, i18n: Translator):
    buttons = i18n.get("buttons.interests", only_title=True)
    msg_text = message.text

    if msg_text == buttons.get("back"):
        await show_main_menu(message, state, user, i18n)

    elif msg_text == buttons.get("topics"):
        user_topic = user.topic
        topics = i18n.get("buttons.topics")
        btn_data = {k: v for k, v, in topics.items() if k != user_topic}
        await message.answer(
            i18n.get("messages.choose_interests"),
            reply_markup=get_keyboard_by_data(
                btn_data.values()
            )
        )
        await state.set_state(Registration.choose_interests)
        await state.update_data(current_setting_key="topic")

    elif msg_text == buttons.get("gender"):
        buttons = i18n.get("system.search_gender")
        buttons_data = [v for k, v in buttons.items() if user.search_gender != k]
        buttons_data.append(i18n.get("buttons.back"))
        danger = i18n.get("messages.danger_gender") \
            if user.gender == UserGender.ANY else ""
        await message.answer(
            i18n.get("messages.choose_search_gender", danger=danger),
            reply_markup=get_keyboard_by_data(buttons_data)
        )
        await state.set_state(Registration.choose_interests)
        await state.update_data(current_setting_key="search_gender")


@router.message(Registration.settings)
async def settings_process(message: Message, state: FSMContext,
                           user: User, i18n: Translator):
    buttons = i18n.get("buttons.settings", only_title=True)
    msg_text = message.text

    if msg_text == buttons.get("back"):
        await show_main_menu(message, state, user, i18n)
    else:
        setting_key_mapper = get_setting_key_mapper(i18n)
        settings_key = setting_key_mapper.get(msg_text)
        dtn_data = []
        if "language" in settings_key:
            raw_user_setting_value = getattr(user, settings_key, None)
            user_setting_value = raw_user_setting_value.upper() \
                if isinstance(raw_user_setting_value, str) else None
            dtn_data = [{"title": i.value} for i in UserLanguage if user_setting_value != i.name]
        elif "gender" in settings_key:
            buttons = i18n.get("system.gender")
            dtn_data = [v for k, v in buttons.items() if user.gender != k]
        dtn_data.append(i18n.get("buttons.back"))
        await message.answer(
            i18n.get(f"messages.choose_{settings_key}"),
            reply_markup=get_keyboard_by_data(
                dtn_data
            )
        )
        await state.set_state(Registration.choose_settings)
        await state.update_data(current_setting_key=settings_key)


@router.message(Registration.choose_interests)
async def choose_interests_process(message: Message, state: FSMContext,
                                   user: User, i18n: Translator):
    if message.text == i18n.get("buttons.back.title"):
        await show_interests_menu(message, state, user, i18n)
    else:
        current_setting_key = await state.get_value("current_setting_key")
        await user_client.update_user_data(
            user, i18n, message.text, current_setting_key
        )
        await show_interests_menu(message, state, user, i18n)


@router.message(Registration.choose_settings)
async def choose_settings_process(message: Message, state: FSMContext,
                                  user: User, i18n: Translator):
    if message.text == i18n.get("buttons.back.title"):
        await show_settings_menu(message, state, user, i18n)
    else:
        current_setting_key = await state.get_value("current_setting_key")
        await user_client.update_user_data(
            user, i18n, message.text, current_setting_key
        )

        i18n.force_set_lang(user.interface_language)
        await show_settings_menu(message, state, user, i18n)


# fixme: протестировать на случайный ввод (не по кнопкам)
# fixme: логирование
