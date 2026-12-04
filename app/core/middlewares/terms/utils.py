from app.bot.keyboards.inline_keyboards import get_keyboard_by_data


def get_terms_buttons(i18n):
    buttons = i18n.get("system.buttons.terms")
    return get_keyboard_by_data(
        buttons.values()
    )
