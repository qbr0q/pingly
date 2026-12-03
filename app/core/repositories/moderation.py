from sqlmodel import select

from app.core.shemas.match import MatchResultDTO
from app.core.shemas.report import ReportSaveDTO
from app.core.enums.report import ReportStatus, RestrictionType, RestrictionReasonCode
from app.database.models.room import ChatRoom, RoomParticipant
from app.database.models.report import Report, UserRestriction
from .base import BaseRepository


class ModerationRepository(BaseRepository):
    @staticmethod
    async def get_participant_id(session, report_data: ReportSaveDTO):
        statement = select(RoomParticipant).where(
            RoomParticipant.room_id == report_data.room_id,
            RoomParticipant.telegram_id != report_data.reporter_id
        )
        result = await session.exec(statement)
        reported_data = result.one_or_none()
        return reported_data.telegram_id if reported_data else None

    @staticmethod
    def create_report(session, report_data: ReportSaveDTO):
        new_report = Report(
            **report_data.model_dump()
        )
        session.add(new_report)

    @staticmethod
    async def get_pending_reports(session, cutoff):
        statement = select(Report).where(
            Report.status == ReportStatus.PENDING,
            Report.decision_at.is_(None),
            Report.created_at >= cutoff,
        )

        result = await session.exec(statement)
        return result.all()

    @staticmethod
    async def get_active_restriction(
            session, reported_id, now, restriction_type=RestrictionType.SEARCH
    ):
        restriction_statement = select(
            UserRestriction
        ).where(
            UserRestriction.user_id == reported_id,
            UserRestriction.restriction_type == restriction_type,
            UserRestriction.revoked_at.is_(None),
            (
                    UserRestriction.expires_at.is_(None)
                    | (UserRestriction.expires_at > now)
            )
        )

        restriction_result = await session.exec(
            restriction_statement
        )

        existing_restriction = restriction_result.first()
        return existing_restriction

    @staticmethod
    def create_restriction(
            session, reported_id, report_id, expires_at, report_reason_code
    ):
        session.add(
            UserRestriction(
                user_id=reported_id,
                restriction_type=RestrictionType.SEARCH,
                restriction_reason_code=RestrictionReasonCode.AUTO_MANY_REPORTS,
                report_reason_code=report_reason_code,
                source_report_id=report_id,
                expires_at=expires_at
            )
        )


moderation_repo = ModerationRepository()
