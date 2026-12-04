from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from app.bot.handlers.states import Registration
from app.bot.keyboards import reply_keyboards, inline_keyboards
from app.bot.shemas.room import ChatActionDTO
from app.core.locales import Translator
from .mapper import COMMAND_TO_ACTION_MAP


def get_action_config(
    i18n: Translator,
    is_host: bool,
    lang: str | None = None,
):
    main_menu_buttons = reply_keyboards.get_keyboard_by_path(
        "buttons.main_menu",
        lang=lang,
    )

    msg_partner_stop = i18n.get(
        "messages.partner_stop",
        lang=lang,
    )
    msg_stop = i18n.get(
        "messages.stop",
        lang=lang,
    )

    next_config = ChatActionDTO(
        text=msg_stop if is_host else msg_partner_stop,
        state=Registration.waiting if is_host else Registration.main_menu,
        markup=reply_keyboards.get_keyboard_by_path(
            "buttons.waiting",
            lang=lang,
        ) if is_host else main_menu_buttons,
        is_chat_finish=True,
    )

    stop_config = ChatActionDTO(
        text=msg_stop if is_host else msg_partner_stop,
        state=Registration.main_menu,
        markup=main_menu_buttons,
        is_chat_finish=True,
    )

    return {
        "next": next_config,
        "stop": stop_config
    }


def get_chat_action(msg_value: str, i18n: Translator) -> str | None:
    if msg_value in COMMAND_TO_ACTION_MAP:
        return COMMAND_TO_ACTION_MAP[msg_value]

    buttons = i18n.get(
        "buttons.active_chat",
        only_title_reverse=True,
    )

    return buttons.get(msg_value)


def get_profile_buttons(i18n):
    btn_data = []
    for k, v in i18n.get("system.buttons").items():
        btn = v.copy()
        btn["data"] = f"profile:{k}"
        btn_data.append(btn)
    return inline_keyboards.get_keyboard_by_data(btn_data)


def get_profile_config(
    i18n: Translator
):
    return ChatActionDTO(
        text=i18n.get(
            "messages.profile.want_to_send"
        ),
        markup=get_profile_buttons(i18n)
    )


def get_report_keyboard(i18n, room_id, lang):
    base_buttons = i18n.get("buttons.report", lang=lang)

    data_buttons = []
    for data_btn in base_buttons.values():
        data_btn = data_btn.copy()
        data_btn["data"] = f"{data_btn['data']}:{room_id}"
        data_buttons.append(data_btn)

    return inline_keyboards.get_keyboard_by_data(data_buttons)
