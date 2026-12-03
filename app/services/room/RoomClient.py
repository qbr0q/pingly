from datetime import datetime
import uuid

from app.services.redis import redis_manager
from app.core.enums.redis import StreamType
from app.core.services.base import BaseService
from app.core.shemas.match import MatchResultDTO
from app.core.repositories.room import chat_repo


class RoomClient(BaseService):
    def __init__(self):
        super().__init__()
        self.redis = redis_manager.client
        self.chat_repo = chat_repo

    async def create_room(self, *args):
        room_id = self._generate_room_id()

        await self.redis.sadd(
            f"{StreamType.ROOM}:{room_id}", *args
        )
        return room_id

    @staticmethod
    def _generate_room_id():
        return str(uuid.uuid4())

    async def _get_user_room_id(self, user_id):
        return await self.redis.get(f"{StreamType.USER}:{user_id}:{StreamType.ROOM}")

    async def _get_other_members(self, room_id, current_user_id):
        all_members = await self.redis.smembers(f"{StreamType.ROOM}:{room_id}")
        return all_members - {str(current_user_id)}

    async def get_receiver_ids(self, current_user_id):
        room_id = await self._get_user_room_id(current_user_id)
        other_members = await self._get_other_members(room_id, current_user_id)
        return other_members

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


room_manager = RoomClient()
