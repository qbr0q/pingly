from enum import StrEnum


class StreamType(StrEnum):
    QUEUE = "queue"
    ROOM = "room"
    USER = "user"
    ACTIVE = "active_users"
    QUEUED_SET = "set"

    PREFERENCE_GENDER = "gender"
    PREFERENCE_SEARCH_GENDER = "search_gender"


class MatchResult(StrEnum):
    MATCHED = "matched"
    UNKNOWN = "unknown"
