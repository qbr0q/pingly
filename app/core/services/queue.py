from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from app.bot.handlers.states import Registration
from app.bot.handlers.utils import set_user_state
from app.bot.keyboards import reply_keyboards
from app.core.locales import Translator
from app.core.enums.user import UserTopic
from app.core.enums.redis import MatchResult
from app.core.enums.report import RestrictionMessageType
from app.core.services.moderation import moderation_service
from app.core.services.moderation.utils import send_restriction_message
from app.core.shemas.report import RestrictionMessageDTO
from app.database.models import User
from app.services.queue import queue_manager
from app.services.room import room_manager
from app.services.user import user_client
from app.taskiq.tasks import search_timeout


class QueueService:
    @staticmethod
    async def process_search(
            message: Message,
            state: FSMContext,
            user: User,
            i18n: Translator,
            topic=None
    ):
        active_restriction = await moderation_service.has_user_restriction(
            user.telegram_id
        )
        if active_restriction:
            message_data = RestrictionMessageDTO(
                bot=message.bot,
                user_id=user.telegram_id,
                expires_at=active_restriction.expires_at,
                reason_code=active_restriction.report_reason_code,
                message_type=RestrictionMessageType.ACTIVE
            )
            await send_restriction_message(message_data)
            return

        if topic is None:
            await message.answer(
                i18n.get(
                    "messages.search_process"
                ),
                reply_markup=reply_keyboards.get_keyboard_by_path("buttons.waiting")
            )
        await state.set_state(Registration.waiting)

        await queue_manager.throw_user_preference(user)
        result = await queue_manager.process_search(user, topic)
        if result.status == MatchResult.MATCHED:
            for chat_id in result.user_ids:
                receive_lang = await user_client.get_user_preference(
                    chat_id, "interface_language"
                )
                await message.bot.send_message(
                    chat_id=chat_id, text=i18n.get("messages.found", lang=receive_lang),
                    reply_markup=reply_keyboards.get_keyboard_by_path(
                        "buttons.active_chat", lang=receive_lang
                    )
                )
                await set_user_state(
                    state, Registration.active_chat, message.bot.id, chat_id
                )
            await room_manager.save_chat(result, user)
        else:
            if result.queue_set_key.split(":")[-2] != UserTopic.ALL:
                await search_timeout.kiq(
                    user_id=user.telegram_id,
                    queue_set_key=result.queue_set_key
                )


queue_service = QueueService()
