from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from app.bot.handlers.utils import set_user_state
from app.core.services.base import BaseService
from app.core.services.queue import queue_service
from app.core.repositories.room import chat_repo
from app.services.queue import queue_manager
from app.services.room import room_manager
from app.services.user import user_client
from .utils import get_action_config, get_report_keyboard, \
    get_chat_action, get_profile_config


class RoomService(BaseService):
    def __init__(self):
        super().__init__()
        self.chat_repo = chat_repo

    async def process_active_chat(
            self, message, state, user, i18n
    ) -> None:
        receiver_ids = await room_manager.get_receiver_ids(
            str(message.from_user.id)
        )
        msg_value = message.text
        action = get_chat_action(msg_value, i18n)

        if action:
            await self.handle_chat_action(
                message,
                action,
                state,
                user,
                receiver_ids,
                i18n,
            )
        else:
            await self.forward_chat_message(
                message,
                receiver_ids,
            )

    async def handle_chat_action(
            self,
            message,
            action,
            state,
            user,
            receiver_ids,
            i18n,
    ):
        bot = message.bot
        is_finish = False
        room_id = None

        if action == "profile":
            chat_action = get_profile_config(
                i18n
            )
            await bot.send_message(
                chat_id=user.telegram_id,
                text=chat_action.text,
                reply_markup=chat_action.markup,
            )
            return

        for chat_id in receiver_ids | {user.telegram_id}:
            is_host = chat_id == user.telegram_id
            receive_lang = await user_client.get_user_preference(
                chat_id,
                "interface_language",
            )
            action_config = get_action_config(
                i18n,
                is_host,
                receive_lang,
            ).get(action)

            await bot.send_message(
                chat_id=chat_id,
                text=action_config.text,
                reply_markup=action_config.markup,
            )
            if action_config.is_chat_finish:
                room_id = await queue_manager.get_user_room_id(chat_id)
                await self.leave_chat(
                    state, action_config.state,
                    chat_id, bot.id
                )

                await bot.send_message(
                    chat_id=chat_id,
                    text=i18n.get("messages.report.base", lang=receive_lang),
                    reply_markup=get_report_keyboard(
                        i18n, room_id, receive_lang
                    )
                )
                is_finish = True
        if is_finish and room_id:
            await room_manager.close_chat(room_id)
        if action == "next":
            await queue_service.process_search(message, state, user, i18n)

    @staticmethod
    async def forward_chat_message(message, receiver_ids):
        for chat_id in receiver_ids:
            await message.bot.copy_message(
                chat_id=chat_id,
                from_chat_id=message.chat.id,
                message_id=message.message_id,
            )

    @staticmethod
    async def leave_chat(state, new_state, u_id, bot_id):
        await queue_manager.leave_chat(
            u_id
        )
        await set_user_state(state, new_state, bot_id, u_id)


room_service = RoomService()
