from app.bot.keyboards.utils import get_inline_keyboard
from app.bot.shemas.keyboards import InlineButtonDTO
from app.core.locales import i18n


def get_keyboard_by_path(path, lang=None):
    buttons = i18n.get(path, lang=lang)

    if "title" in buttons:
        buttons_data = [InlineButtonDTO(**buttons)]
    else:
        buttons_data = [
            InlineButtonDTO(**button)
            for button in buttons.values()
        ]
    return get_inline_keyboard(buttons_data)


def get_keyboard_by_data(btn_data):
    buttons_data = [
        InlineButtonDTO(**button) for button in btn_data
    ]
    return get_inline_keyboard(buttons_data)
