from enum import StrEnum


class StreamType(StrEnum):
    QUEUE = "queue"
    ROOM = "room"
    USER = "user"
    ACTIVE = "active_users"
    QUEUED_SET = "set"

    PREFERENCE = "preference"


class MatchResult(StrEnum):
    MATCHED = "matched"
    UNKNOWN = "unknown"
