from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from app.bot.handlers.states import Registration
from app.bot.handlers.utils import set_user_state
from app.bot.keyboards import reply_keyboards
from app.core.locales import Translator
from app.core.enums.redis import MatchResult
from app.core.services import room_service
from app.database.models import User
from app.services.queue import queue_manager


class QueueService:
    @staticmethod
    async def process_search(message: Message, state: FSMContext,
                             user: User, i18n: Translator):
        await message.answer(
            i18n.get("messages.search_process"),
            reply_markup=reply_keyboards.get_keyboard_by_path("buttons.waiting")
        )
        await state.set_state(Registration.waiting)

        await queue_manager.throw_user_preference(user)
        result = await queue_manager.process_search(user)
        if result.status == MatchResult.MATCHED:
            for chat_id in result.user_ids:
                await message.bot.send_message(
                    chat_id=chat_id, text=i18n.get("messages.found"),
                    reply_markup=reply_keyboards.get_keyboard_by_path("buttons.active_chat")
                )
                await set_user_state(
                    state, Registration.active_chat, message.bot.id, chat_id
                )
            await room_service.save_chat(result, user)


queue_service = QueueService()
