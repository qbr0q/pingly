import uuid

from pydantic import BaseModel


class ReportSaveDTO(BaseModel):
    room_id: uuid.UUID
    reporter_id: int
    reason: str
    reported_id: int | None = None
