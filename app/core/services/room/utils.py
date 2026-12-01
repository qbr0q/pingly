from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from app.bot.handlers.states import Registration
from app.bot.keyboards import reply_keyboards, inline_keyboards
from app.bot.shemas.room import ChatActionDTO
from app.bot.shemas.keyboards import InlineButtonDTO
from app.bot.keyboards import inline_keyboards
from app.core.locales import Translator
from app.database.models import User
from .mapper import COMMAND_TO_ACTION_MAP


def get_action_config(
    user: User,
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
        state=Registration.waiting,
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

    profile_config = get_profile_config(
        user.telegram_id,
        i18n,
        is_host,
        lang,
    )

    return {
        "next": next_config,
        "stop": stop_config,
        "profile": profile_config,
    }


def get_chat_action(msg_value: str, i18n: Translator) -> str | None:
    if msg_value in COMMAND_TO_ACTION_MAP:
        return COMMAND_TO_ACTION_MAP[msg_value]

    buttons = i18n.get(
        "buttons.active_chat",
        only_title_reverse=True,
    )

    return buttons.get(msg_value)


def get_profile_config(
    user_id: int,
    i18n: Translator,
    is_host: bool,
    lang: str | None = None,
):
    return ChatActionDTO(
        text=i18n.get(
            "messages.send_profile" if is_host
            else "messages.profile_link",
            lang=lang,
        ),
        markup=inline_keyboards.get_inline_keyboard([
            InlineButtonDTO(
                title=i18n.get(
                    "buttons.send_profile.title",
                    lang=lang,
                ),
                url=f"tg://user?id={user_id}",
            )
        ]) if not is_host else None
    )


def get_report_keyboard(i18n, room_id, lang):
    base_buttons = i18n.get("buttons.report", lang=lang)

    data_buttons = []
    for data_btn in base_buttons.values():
        data_btn = data_btn.copy()
        data_btn["data"] = f"{data_btn['data']}:{room_id}"
        data_buttons.append(data_btn)

    return inline_keyboards.get_keyboard_by_data(data_buttons)
