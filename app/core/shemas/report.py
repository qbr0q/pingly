import uuid
from datetime import datetime

from aiogram import Bot

from pydantic import BaseModel, ConfigDict


class ReportSaveDTO(BaseModel):
    room_id: uuid.UUID
    reporter_id: int
    reason_code: str
    reported_id: int | None = None


class RestrictionMessageDTO(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    bot: Bot
    user_id: int
    expires_at: datetime
    reason_code: str
    message_type: str
