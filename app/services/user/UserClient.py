from app.services.queue import queue_manager


class UserClient:
    def __init__(self):
        self.queue_manager = queue_manager

    async def get_user_preference(self, u_id, preference_key):
        user_preferences = await self.queue_manager.get_user_preferences(
            u_id
        )
        return user_preferences.get(preference_key)


user_client = UserClient()
