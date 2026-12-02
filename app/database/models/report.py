from datetime import datetime
from uuid import UUID

from sqlalchemy import BigInteger, Column, DateTime, String, func
from sqlmodel import Field, SQLModel

from app.core.enums.report import ReportStatus


class Report(SQLModel, table=True):
    __tablename__ = "report"

    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            nullable=False,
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
    reason: str = Field(
        max_length=32,
    )
    status: str = Field(
        default=ReportStatus.PENDING,
        max_length=16,
    )
