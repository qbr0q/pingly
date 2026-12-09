from app.core.enums.redis import StreamType, MatchResult
from app.core.shemas.match import MatchResultDTO
from app.database.models import User
from app.services.room import room_manager
from app.services.redis import redis_manager
from .script import MATCH_OR_QUEUE_SCRIPT, REMOVE_FROM_QUEUE_SCRIPT


class QueueClient:
    def __init__(self):
        self.redis = redis_manager.client
        self.room_manager = room_manager
        self._lrem_count = 0
        self._register_scripts()

    def _register_scripts(self):
        self._match_script = self.redis.register_script(
            MATCH_OR_QUEUE_SCRIPT
        )
        self._remove_script = self.redis.register_script(
            REMOVE_FROM_QUEUE_SCRIPT
        )

    @staticmethod
    def get_wait_queue_keys(user, topic=None):
        queue_key = f"{StreamType.QUEUE}:{user.search_language}:{topic or user.topic}"
        queue_set_key = f"{queue_key}:{StreamType.QUEUED_SET}"
        return queue_key, queue_set_key

    @staticmethod
    def get_user_mapping_room(u_id):
        return f"{StreamType.USER}:{u_id}:{StreamType.ROOM}"

    @staticmethod
    def get_room_key(room_id):
        return f"{StreamType.ROOM}:{room_id}"

    async def get_user_room_id(self, u_id):
        user_room_key = self.get_user_mapping_room(u_id)
        return await self.redis.get(
            user_room_key
        )

    async def get_user_room(self, u_id):
        room_id = await self.get_user_room_id(u_id)
        return self.get_room_key(room_id)

    async def process_search(self, user: User, topic=None):
        user_id = str(user.telegram_id)

        queue_key, queue_set_key = self.get_wait_queue_keys(
            user, topic
        )
        active_key = StreamType.ACTIVE

        status, partner_id = await self._match_script(
            keys=[queue_key, queue_set_key, active_key],
            args=[user_id, user.gender, user.search_gender]
        )

        if status == MatchResult.MATCHED:
            # создает руму участников
            room_id = await self.room_manager.create_room(
                user_id, partner_id
            )
            # обновляем статусы
            await self._update_status(room_id, user_id, partner_id)

            return MatchResultDTO(
                status=MatchResult.MATCHED,
                room_id=room_id,
                user_ids={user_id, partner_id},
                queue_set_key=queue_set_key
            )
        return MatchResultDTO(
            status=MatchResult.UNKNOWN,
            queue_set_key=queue_set_key
        )

    async def _update_status(self, room_id, *user_ids):
        for u_id in user_ids:
            # проставляем связь user -> room
            await self.redis.set(
                self.get_user_mapping_room(u_id), room_id
            )
            # добавление пользователей в множество "активных"
            await self.redis.sadd(
                StreamType.ACTIVE, u_id
            )

    async def remove_from_queue(self, user):
        queue_key, queue_set_key = self.get_wait_queue_keys(user)

        await self._remove_script(
            keys=[queue_key, queue_set_key],
            args=[str(user.telegram_id), self._lrem_count]
        )

    async def leave_chat(self, u_id):
        room_key = await self.get_user_room(u_id)

        await self.remove_from_room(u_id, room_key)
        await self.remove_from_active(u_id)
        await self.del_user_mapping_room(u_id)

    async def remove_from_room(self, u_id, room_key):
        await self.redis.srem(
            room_key, u_id
        )

    async def remove_from_active(self, u_id):
        await self.redis.srem(
            StreamType.ACTIVE, u_id
        )

    async def del_user_mapping_room(self, u_id):
        user_room_mapping_key = self.get_user_mapping_room(
            u_id
        )
        await self.redis.delete(
            user_room_mapping_key
        )

    async def is_member(self, user_id, set_name):
        return await self.redis.sismember(
            set_name, user_id
        )

    async def throw_user_preference(self, user):
        payload = self._get_preference_payload(user)

        await self.redis.hset(
            f"{StreamType.USER}:{user.telegram_id}:{StreamType.PREFERENCE}",
            mapping=payload
        )

    @staticmethod
    def _get_preference_payload(user):
        return {
            "gender": user.gender,
            "search_gender": user.search_gender,
            "interface_language": user.interface_language,
        }

    @staticmethod
    def _get_preference_key(u_id):
        return f"{StreamType.USER}:{u_id}:{StreamType.PREFERENCE}"

    async def get_user_preferences(self, u_id):
        preference_key = self._get_preference_key(u_id)
        user_preferences = await self.redis.hgetall(
            preference_key
        )
        return user_preferences

    async def update_user_preference(self, user_id: int, field: str, value):
        preference_key = self._get_preference_key(user_id)
        await self.redis.hset(
            preference_key,
            field,
            value
        )


queue_manager = QueueClient()
