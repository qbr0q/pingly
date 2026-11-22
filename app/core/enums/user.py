from enum import StrEnum


class UserStatus(StrEnum):
    IDLE = "idle"
    SEARCHING = "searching"
    IN_CHAT = "in_chat"
    BANNED = "banned"


class UserLanguage(StrEnum):
    RU = "Русский 🇷🇺"
    EN = "English 🇬🇧"


class UserGender(StrEnum):
    MALE = "m"
    FEMALE = "f"
    ANY = "any"


class UserTopic(StrEnum):
    ALL = "all"
