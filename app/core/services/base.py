from app.database.utils import get_session


class BaseService:
    def __init__(self):
        self.local_session = get_session
