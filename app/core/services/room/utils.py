from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from app.bot.handlers.states import Registration
from app.bot.keyboards import reply_keyboards, inline_keyboards
from app.bot.shemas.room import ChatActionDTO
from app.bot.shemas.keyboards import InlineButtonDTO
from app.bot.keyboards import inline_keyboards
from app.core.locales import Translator
from app.database.models import User


def get_action_config(user: User, i18n: Translator):
    main_menu_buttons = reply_keyboards.get_keyboard_by_path("buttons.main_menu")
    msg_partner_stop = i18n.get("messages.partner_stop")
    msg_stop = i18n.get("messages.stop")

    next_config = ChatActionDTO(
        current_user_message=msg_stop,
        partner_message=msg_partner_stop,
        current_user_state=Registration.waiting,
        partner_state=Registration.main_menu,
        current_user_markup=reply_keyboards.get_keyboard_by_path("buttons.waiting"),
        partner_markup=main_menu_buttons,
        is_chat_finish=True
    )
    stop_config = ChatActionDTO(
        current_user_message=msg_stop,
        partner_message=msg_partner_stop,
        current_user_state=Registration.main_menu,
        partner_state=Registration.main_menu,
        current_user_markup=main_menu_buttons,
        partner_markup=main_menu_buttons,
        is_chat_finish=True
    )
    profile_config = get_profile_config(user, i18n)

    return {
        i18n.get("buttons.active_chat.next.title"): next_config,
        i18n.get("buttons.active_chat.stop.title"): stop_config,
        i18n.get("buttons.active_chat.profile.title"): profile_config
    }


def get_profile_config(user, i18n):
    profile_config = ChatActionDTO(
        partner_message=i18n.get("messages.profile_link"),
        partner_markup=inline_keyboards.get_inline_keyboard([
            InlineButtonDTO(
                title=i18n.get("buttons.send_profile.title"),
                url=f"tg://user?id={user.telegram_id}"
            )
        ]),
        current_user_message=i18n.get("messages.send_profile")
    )
    return profile_config


def get_report_keyboard(i18n, room_id):
    base_buttons = i18n.get("buttons.report")

    data_buttons = []
    for data_btn in base_buttons.values():
        data_btn = data_btn.copy()
        data_btn["data"] = f"{data_btn['data']}:{room_id}"
        data_buttons.append(data_btn)

    return inline_keyboards.get_keyboard_by_data(data_buttons)
