from pydantic import BaseModel


class MatchResultDTO(BaseModel):
    status: str
    queue_set_key: str | None = None
    room_id: str | None = None
    user_ids: set[int] = None
