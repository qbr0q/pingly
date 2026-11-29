from sqlmodel import select

from app.core.shemas.match import MatchResultDTO
from app.database.models.room import ChatRoom, RoomParticipant
from .base import BaseRepository


class ChatRepository(BaseRepository):
    @staticmethod
    def save_room(chat_result: MatchResultDTO, user):
        new_room = ChatRoom(
            room_id=chat_result.room_id,
            language=user.search_language,
            topic=user.topic
        )
        return new_room

    @staticmethod
    def save_participants(chat_result: MatchResultDTO):
        participant_records = []
        for u_id in chat_result.user_ids:
            new_room_participant = RoomParticipant(
                room_id=chat_result.room_id,
                telegram_id=u_id
            )
            participant_records.append(new_room_participant)
        return participant_records

    @staticmethod
    async def get_room_record(session, room_id):
        statement = select(ChatRoom).where(ChatRoom.room_id == room_id)
        result = await session.exec(statement)
        return result.one_or_none()


chat_repo = ChatRepository()
