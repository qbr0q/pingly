import asyncio

from app.bot.keyboards import inline_keyboards
from app.core import settings
from app.core.locales import i18n
from app.services.queue import queue_manager
from app.taskiq.broker import broker
from app.taskiq.bot import bot


@broker.task
async def search_timeout(user_id: int, queue_set_key: str):
    user_preference = await queue_manager.get_user_preferences(user_id)
    user_lang = user_preference.get("interface_language")

    await asyncio.sleep(
        settings.tasks.search_timeout
    )
    if not await queue_manager.is_member(user_id, queue_set_key):
        return None

    await bot.send_message(
        chat_id=user_id,
        text=i18n.get(
            "messages.search_timeout.timeout",
            lang=user_lang
        ),
        reply_markup=inline_keyboards.get_keyboard_by_path(
            "buttons.search_timeout",
            lang=user_lang
        )
    )
