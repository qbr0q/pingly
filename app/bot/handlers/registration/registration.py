from aiogram import Router
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from app.bot.handlers.states import Registration
from app.bot.handlers.registration.mapper import BTN_TO_LANG_MAP
from app.bot.handlers.utils import show_main_menu
from app.bot.keyboards.reply_keyboards import get_keyboard_by_path, get_keyboard_by_data
from app.core.enums.user import UserLanguage, UserGender
from app.core.locales import Translator
from app.database.models import User
from app.services.queue import queue_manager
from app.services.room import room_manager
from .utils import process_search, get_action_config, \
    leave_chat, show_interests_menu, show_settings_menu, \
    get_setting_key_mapper, update_user_data


router = Router()


@router.message(Registration.language_choice)
async def language_process(message: Message, state: FSMContext,
                           i18n: Translator, user: User):
    db_lang = BTN_TO_LANG_MAP.get(message.text)
    user.interface_language = db_lang

    i18n.force_set_lang(user.interface_language)
    await show_main_menu(message, state, user, i18n)


@router.message(Registration.main_menu)
async def main_menu_process(message: Message, state: FSMContext,
                            user: User, i18n: Translator):
    buttons = i18n.get("buttons.main_menu", only_title=True)
    msg_text = message.text

    if msg_text == buttons.get("next"):
        await process_search(message, state, user, i18n)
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
            i18n.get("message.cancel_search"),
            reply_markup=get_keyboard_by_path("buttons.main_menu")
        )
        await state.set_state(Registration.main_menu)


@router.message(Registration.active_chat)
async def active_chat_process(message: Message, state: FSMContext,
                              user: User, i18n: Translator):
    buttons = i18n.get("buttons.active_chat", only_title=True)

    receiver_ids = await room_manager.get_receiver_ids(
        str(message.from_user.id)
    )
    msg_text = message.text

    if msg_text in buttons.values():
        btn_to_msg_map = get_action_config(i18n)
        action_config = btn_to_msg_map.get(
            msg_text
        )
        receiver_message = action_config.partner_message
        await leave_chat(
            state, action_config.current_user_state,
            user.telegram_id, message.bot.id
        )
        await message.answer(
            action_config.current_user_message,
            reply_markup=action_config.current_user_markup
        )
        if msg_text == buttons.get("next"):
            await process_search(message, state, user, i18n)
    else:
        receiver_message = msg_text
        action_config = None

    for chat_id in receiver_ids:
        await message.bot.send_message(
            chat_id=chat_id, text=receiver_message,
            reply_markup=action_config.partner_markup if action_config else None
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
            i18n.get("message.choose_interests"),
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
        danger = i18n.get("message.danger_gender") \
            if user.gender == UserGender.ANY else ""
        await message.answer(
            i18n.get("message.choose_search_gender", danger=danger),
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
            i18n.get(f"message.choose_{settings_key}"),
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
        update_user_data(user, i18n, message.text, current_setting_key)
        await show_interests_menu(message, state, user, i18n)


@router.message(Registration.choose_settings)
async def choose_settings_process(message: Message, state: FSMContext,
                                  user: User, i18n: Translator):
    if message.text == i18n.get("buttons.back.title"):
        await show_settings_menu(message, state, user, i18n)
    else:
        current_setting_key = await state.get_value("current_setting_key")
        update_user_data(user, i18n, message.text, current_setting_key)

        i18n.force_set_lang(user.interface_language)
        await show_settings_menu(message, state, user, i18n)


# fixme: разбить message, button и тд для i18n в ENUM-справочники для единого источника истины
# fixme: протестировать на случайный ввод (не по кнопкам)
