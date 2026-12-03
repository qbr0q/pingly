from app.services.queue import queue_manager
from app.bot.handlers.utils import get_system_map


class UserClient:
    def __init__(self):
        self.queue_manager = queue_manager

    async def get_user_preference(self, u_id, preference_key):
        user_preferences = await self.queue_manager.get_user_preferences(
            u_id
        )
        return user_preferences.get(preference_key)

    async def update_user_data(self, user, i18n, value, field):
        system_map = get_system_map(i18n)

        if value not in system_map:
            return

        mapped_value = system_map.get(value)
        setattr(
            user, field, mapped_value
        )

        await self.queue_manager.update_user_preference(
            user.telegram_id, field, mapped_value
        )


user_client = UserClient()
