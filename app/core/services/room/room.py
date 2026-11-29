from datetime import datetime

from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from app.bot.handlers.command.utils import get_button_command_map
from app.bot.handlers.states import Registration
from app.bot.handlers.utils import set_user_state
from app.bot.keyboards import inline_keyboards
from app.core.shemas.match import MatchResultDTO
from app.core.shemas.chat import ActivChatResponseDTO
from app.core.services.base import BaseService
from app.core.repositories.room import chat_repo
from app.services.queue import queue_manager
from app.services.room import room_manager
from .utils import get_action_config


class RoomService(BaseService):
    def __init__(self):
        super().__init__()
        self.chat_repo = chat_repo

    async def process_active_chat(self, message, state, user, i18n) -> None:
        active_chat_response = await self.build_active_chat_response(
            message, state, user, i18n
        )
        for chat_id in active_chat_response.receiver_ids:
            await message.bot.send_message(
                chat_id=chat_id,
                text=active_chat_response.receiver_message,
                reply_markup=active_chat_response.action_config.partner_markup
                if active_chat_response.action_config else None,
            )
        if active_chat_response.action_config.is_chat_finish:
            for chat_id in active_chat_response.receiver_ids | {user.telegram_id}:
                await message.bot.send_message(
                    chat_id=chat_id,
                    text=i18n.get("messages.report"),
                    reply_markup=inline_keyboards.get_keyboard_by_path(
                        "buttons.report"
                    )
                )
            await self.close_chat(active_chat_response.room_id)

    async def build_active_chat_response(self, message, state, user, i18n):
        buttons = i18n.get("buttons.active_chat", only_title=True)
        room_id = None

        receiver_ids = await room_manager.get_receiver_ids(
            str(message.from_user.id)
        )
        msg_value = message.text
        if msg_value.startswith("/"):
            button_command_map = get_button_command_map(i18n)
            msg_value = button_command_map.get(msg_value, msg_value)

        if msg_value in buttons.values():
            btn_to_msg_map = get_action_config(user, i18n)
            action_config = btn_to_msg_map.get(
                msg_value
            )
            receiver_message = action_config.partner_message
            if action_config.is_chat_finish:
                room_id = await queue_manager.get_user_room_id(user.telegram_id)
                await self.leave_chat(
                    state, action_config.current_user_state,
                    user.telegram_id, message.bot.id
                )
                if msg_value == buttons.get("next"):
                    await queue_manager.process_search(user)
            await message.answer(
                action_config.current_user_message,
                reply_markup=action_config.current_user_markup
            )
        else:
            receiver_message = msg_value
            action_config = None

        return ActivChatResponseDTO(
            action_config=action_config,
            receiver_ids=receiver_ids,
            receiver_message=receiver_message,
            room_id=room_id
        )

    async def leave_chat(self, state, new_state, u_id, bot_id):
        left_user_id = await queue_manager.leave_chat(
            u_id
        )
        await set_user_state(state, new_state, bot_id, u_id)
        if left_user_id is not None:
            await self.leave_chat(state, Registration.main_menu, left_user_id, bot_id)

    async def save_chat(self, result: MatchResultDTO, user):
        new_room_record = self.chat_repo.save_room(
            result, user
        )
        new_participant_records = self.chat_repo.save_participants(
            result
        )
        async with self.local_session() as session:
            session.add(new_room_record)
            session.add_all(new_participant_records)

    async def close_chat(self, room_id):
        async with self.local_session() as session:
            room_record = await self.chat_repo.get_room_record(
                session, room_id
            )
            room_record.ended_at = datetime.now()


room_service = RoomService()
