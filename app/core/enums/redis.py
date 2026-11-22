from enum import StrEnum


class StreamType(StrEnum):
    QUEUE = "queue"
    ROOM = "room"
    USER_ROOM = "user"
    ACTIVE = "active_users"
    QUEUED_SET = "queued_set"


class MatchResult(StrEnum):
    MATCHED = "matched"
    UNKNOWN = "unknown"
