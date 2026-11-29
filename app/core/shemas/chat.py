from pydantic import BaseModel
from app.bot.shemas.room import ChatActionDTO
import uuid


class ActivChatResponseDTO(BaseModel):
    action_config: ChatActionDTO
    receiver_ids: set[int]
    receiver_message: str
    room_id: uuid.UUID | None
