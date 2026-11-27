from pydantic import BaseModel, ConfigDict
from aiogram.fsm.state import State
from aiogram.types import ReplyKeyboardMarkup, InlineKeyboardMarkup


class ChatActionDTO(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    partner_message: str
    current_user_message: str | None = None
    current_user_state: State | None = None
    partner_state: State | None = None
    current_user_markup: ReplyKeyboardMarkup | None = None
    partner_markup: ReplyKeyboardMarkup | InlineKeyboardMarkup | None = None
    is_chat_finish: bool = False
