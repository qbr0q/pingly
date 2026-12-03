from datetime import datetime
from uuid import UUID

from sqlalchemy import BigInteger, Column, DateTime, String, func
from sqlmodel import Field, SQLModel

from app.core.enums.report import ReportStatus, RestrictionType


class Report(SQLModel, table=True):
    __tablename__ = "report"

    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(
        sa_column=Column(
            DateTime(),
            server_default=func.now(),
            nullable=False,
        )
    )
    decision_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(),
            nullable=True,
        )
    )
    room_id: UUID = Field(
        foreign_key="chat_room.room_id",
        index=True,
    )
    reporter_id: int = Field(
        sa_type=BigInteger,
        index=True,
    )
    reported_id: int = Field(
        sa_type=BigInteger,
        index=True,
    )
    reason_code: str = Field(
        max_length=32,
        foreign_key="rb_report_reason.code",
    )
    status: str = Field(
        default=ReportStatus.PENDING,
        max_length=16,
    )


class UserRestriction(SQLModel, table=True):
    __tablename__ = "user_restriction"

    id: int | None = Field(
        default=None,
        primary_key=True,
    )
    created_at: datetime = Field(
        sa_column=Column(
            DateTime(),
            server_default=func.now(),
            nullable=False,
        )
    )
    user_id: int = Field(
        sa_type=BigInteger,
        index=True,
    )
    restriction_type: str = Field(
        default=RestrictionType.SEARCH,
        max_length=32,
    )
    restriction_reason_code: str = Field(
        foreign_key="rb_restriction_reason.code",
        max_length=32,
    )
    report_reason_code: str = Field(
        foreign_key="rb_report_reason.code",
        max_length=32,
    )
    source_report_id: int | None = Field(
        default=None,
        foreign_key="report.id",
        index=True,
    )
    expires_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(),
            nullable=True,
        )
    )
    revoked_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(),
            nullable=True,
        )
    )
