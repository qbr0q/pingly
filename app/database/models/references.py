from sqlmodel import SQLModel, Field


class BaseReference(SQLModel):
    id: int | None = Field(
        default=None,
        primary_key=True,
    )
    code: str = Field(
        unique=True,
        max_length=32,
        index=True,
    )
    name: str = Field(max_length=64)
    description: str | None = Field(
        default=None,
        max_length=255,
    )


class RbUserStatus(BaseReference, table=True):
    __tablename__ = "rb_user_status"


class RbRestrictionReason(BaseReference, table=True):
    __tablename__ = "rb_restriction_reason"


class RbReportReason(BaseReference, table=True):
    __tablename__ = "rb_report_reason"
