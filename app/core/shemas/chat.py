import uuid

from pydantic import BaseModel, Field

from app.bot.shemas.room import ChatActionDTO


class ActivChatResponseDTO(BaseModel):
    receiver_ids: set[int]
    action_config: ChatActionDTO
    room_id: uuid.UUID | None
