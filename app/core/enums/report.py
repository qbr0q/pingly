from enum import StrEnum


class ReportStatus(StrEnum):
    PENDING = "pending"
    RESOLVED = "resolved"
    REJECTED = "rejected"


class RestrictionType(StrEnum):
    SEARCH = "search"


class RestrictionReasonCode(StrEnum):
    AUTO_MANY_REPORTS = "auto_many_reports"


class RestrictionMessageType(StrEnum):
    RECEIVED = "received"
    ACTIVE = "active"
