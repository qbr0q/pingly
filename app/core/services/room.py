from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from app.bot.handlers.states import Registration
from app.bot.handlers.command.utils import get_button_command_map
from app.bot.handlers.utils import set_user_state
from app.bot.keyboards import reply_keyboards, inline_keyboards
from app.bot.shemas.room import ChatActionDTO
from app.bot.shemas.keyboards import InlineButtonDTO
from app.core.locales import Translator
from app.database.models import User
from app.services.queue import queue_manager
from app.services.room import room_manager


class RoomService:
    async def process_active_chat(self, message, state, user, i18n) -> None:
        action_config, receiver_ids, receiver_message = await self.build_active_chat_response(
            message, state, user, i18n
        )
        for chat_id in receiver_ids:
            await message.bot.send_message(
                chat_id=chat_id,
                text=receiver_message,
                reply_markup=action_config.partner_markup if action_config else None,
            )

    async def build_active_chat_response(self, message, state, user, i18n):
        buttons = i18n.get("buttons.active_chat", only_title=True)

        receiver_ids = await room_manager.get_receiver_ids(
            str(message.from_user.id)
        )
        msg_value = message.text
        if msg_value.startswith("/"):
            button_command_map = get_button_command_map(i18n)
            msg_value = button_command_map.get(msg_value, msg_value)

        if msg_value in buttons.values():
            btn_to_msg_map = self.get_action_config(user, i18n)
            action_config = btn_to_msg_map.get(
                msg_value
            )
            receiver_message = action_config.partner_message
            if action_config.is_chat_finish:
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

        return action_config, receiver_ids, receiver_message

    async def leave_chat(self, state, new_state, u_id, bot_id):
        left_user_id = await queue_manager.leave_chat(
            u_id
        )
        await set_user_state(state, new_state, bot_id, u_id)
        if left_user_id is not None:
            await self.leave_chat(state, Registration.main_menu, left_user_id, bot_id)

    def get_action_config(self, user: User, i18n: Translator):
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
        profile_config = self.get_profile_config(user, i18n)

        return {
            i18n.get("buttons.active_chat.next.title"): next_config,
            i18n.get("buttons.active_chat.stop.title"): stop_config,
            i18n.get("buttons.active_chat.profile.title"): profile_config,
        }

    @staticmethod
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


room_service = RoomService()

