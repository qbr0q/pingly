from pydantic import BaseModel, ConfigDict
from aiogram.fsm.state import State
from aiogram.types import ReplyKeyboardMarkup, InlineKeyboardMarkup


class ChatActionDTO(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    text: str
    state: State | None = None
    markup: ReplyKeyboardMarkup | InlineKeyboardMarkup | None = None
    is_chat_finish: bool = False
