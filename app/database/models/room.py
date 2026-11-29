from datetime import datetime
from typing import Optional, List
from uuid import UUID, uuid4

from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import ForeignKey, Column, Integer, DateTime, func, UniqueConstraint, Index, BigInteger

from app.core.enums.user import UserStatus, UserTopic, UserGender


class ChatRoom(SQLModel, table=True):
    __tablename__ = "chat_room"

    id: int = Field(default=None, primary_key=True)
    room_id: UUID = Field(
        default_factory=uuid4,
        unique=True,
    )
    created_at: datetime = Field(
        sa_column=Column(
            DateTime(),
            default=func.now(),
            server_default=func.now()
        )
    )
    ended_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(),
            nullable=True,
        ),
    )
    language: str = Field(
        max_length=16,
    )
    topic: str = Field(
        max_length=64,
    )


class RoomParticipant(SQLModel, table=True):
    __tablename__ = "room_participant"

    id: int = Field(default=None, primary_key=True)
    room_id: UUID = Field(
        foreign_key="chat_room.room_id"
    )
    telegram_id: int = Field(
        foreign_key="user_profile.telegram_id",
        sa_type=BigInteger,
        index=True,
    )
