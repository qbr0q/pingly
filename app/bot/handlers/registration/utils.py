from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey

from app.bot.handlers.states import Registration
from app.bot.handlers.command.utils import get_button_command_map
from app.bot.keyboards.reply_keyboards import get_keyboard_by_path
from app.bot.shemas.room import ChatActionDTO
from app.core.locales import Translator
from app.core.enums.redis import MatchResult
from app.core.enums.user import UserTopic, UserLanguage
from app.database.models import User
from app.services.queue import queue_manager
from app.services.room import room_manager


async def set_user_state(state, new_state, bot_id, user_id):
    target_key = StorageKey(
        bot_id=bot_id, chat_id=user_id, user_id=user_id
    )
    await state.storage.set_state(target_key, new_state)


async def process_search(message: Message, state: FSMContext,
                         user: User, i18n: Translator):
    await message.answer(
        i18n.get("message.search_process"),
        reply_markup=get_keyboard_by_path("buttons.waiting")
    )
    await state.set_state(Registration.waiting)

    await queue_manager.throw_user_preference(user)
    result = await queue_manager.process_search(user)
    if result.status == MatchResult.MATCHED:
        for chat_id in result.user_ids:
            await message.bot.send_message(
                chat_id=chat_id, text=i18n.get("message.found"),
                reply_markup=get_keyboard_by_path("buttons.active_chat")
            )
            await set_user_state(
                state, Registration.active_chat, message.bot.id, chat_id
            )


def get_action_config(i18n: Translator):
    main_menu_buttons = get_keyboard_by_path("buttons.main_menu")
    msg_partner_stop = i18n.get("message.partner_stop")
    msg_stop = i18n.get("message.stop")

    next_config = ChatActionDTO(
        current_user_message=msg_stop,
        partner_message=msg_partner_stop,
        current_user_state=Registration.waiting,
        partner_state=Registration.main_menu,
        current_user_markup=get_keyboard_by_path("buttons.waiting"),
        partner_markup=main_menu_buttons
    )
    stop_config = ChatActionDTO(
        current_user_message=msg_stop,
        partner_message=msg_partner_stop,
        current_user_state=Registration.main_menu,
        partner_state=Registration.main_menu,
        current_user_markup=main_menu_buttons,
        partner_markup=main_menu_buttons
    )

    return {
        i18n.get("buttons.active_chat.next").get("title"): next_config,
        i18n.get("buttons.active_chat.stop").get("title"): stop_config
    }


async def leave_chat(state, new_state, u_id, bot_id):
    left_user_id = await queue_manager.leave_chat(
        u_id
    )
    await set_user_state(state, new_state, bot_id, u_id)
    if left_user_id is not None:
        await leave_chat(state, Registration.main_menu, left_user_id, bot_id)


async def show_interests_menu(message, state, user, i18n):
    search_topic, search_gender = get_search_info(user, i18n)
    await message.answer(
        i18n.get("message.interests",
                 search_topic=search_topic, search_gender=search_gender),
        reply_markup=get_keyboard_by_path("buttons.interests")
    )
    await state.set_state(Registration.interests)


async def show_settings_menu(message, state, user, i18n):
    rb_gender = i18n.get("system.gender", only_title=True)
    interface_language = getattr(UserLanguage, user.interface_language.upper())
    search_language = getattr(UserLanguage, user.search_language.upper())
    gender = rb_gender.get(user.gender)

    await message.answer(
        i18n.get("message.settings",
                 interface_language=interface_language,
                 search_language=search_language, gender=gender),
        reply_markup=get_keyboard_by_path("buttons.settings")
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


async def build_active_chat_response(message, state, user, i18n):
    buttons = i18n.get("buttons.active_chat", only_title=True)

    receiver_ids = await room_manager.get_receiver_ids(
        str(message.from_user.id)
    )
    msg_value = message.text
    if msg_value.startswith("/"):
        button_command_map = get_button_command_map(i18n)
        msg_value = button_command_map.get(msg_value)

    if msg_value in buttons.values():
        btn_to_msg_map = get_action_config(i18n)
        action_config = btn_to_msg_map.get(
            msg_value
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
        if msg_value == buttons.get("next"):
            await process_search(message, state, user, i18n)
    else:
        receiver_message = msg_value
        action_config = None

    return action_config, receiver_ids, receiver_message


async def process_active_chat(message, state, user, i18n) -> None:
    action_config, receiver_ids, receiver_message = await build_active_chat_response(
        message, state, user, i18n
    )
    for chat_id in receiver_ids:
        await message.bot.send_message(
            chat_id=chat_id,
            text=receiver_message,
            reply_markup=action_config.partner_markup if action_config else None,
        )
