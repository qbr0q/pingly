from app.database.utils import get_session


class BaseRepository:
    def __init__(self):
        self.local_session = get_session
