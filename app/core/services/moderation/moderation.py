from datetime import datetime
from collections import Counter

from app.core.services.base import BaseService
from app.core.shemas.report import ReportSaveDTO, RestrictionMessageDTO
from app.core.enums.report import ReportStatus, RestrictionMessageType
from app.database.models.report import Report
from app.core.repositories.moderation import moderation_repo
from .constant import REPORT_WINDOW
from .utils import get_restriction_duration, send_restriction_message


class ModerationService(BaseService):
    def __init__(self):
        super().__init__()
        self.moderation_repo = moderation_repo

    async def save_report(self, report_data: ReportSaveDTO):
        async with self.local_session() as session:
            participant_id = await self.moderation_repo.get_participant_id(
                session, report_data
            )
            report_data.reported_id = participant_id
            self.moderation_repo.create_report(session, report_data)

    async def process_pending_reports(
            self, session, bot
    ):
        now = datetime.now()
        cutoff = now - REPORT_WINDOW
        reports_by_user: dict[int, list[Report]] = {}

        reports = await self.moderation_repo.get_pending_reports(
            session, cutoff
        )

        for report in reports:
            reports_by_user.setdefault(
                report.reported_id,
                [],
            ).append(report)

        for reported_id, user_reports in reports_by_user.items():
            unique_reporters = {
                report.reporter_id
                for report in user_reports
            }
            duration = get_restriction_duration(
                len(unique_reporters)
            )
            if duration is None:
                continue
            reason_counts = Counter(
                report.reason_code for report in user_reports
            )
            most_common_reason, count = reason_counts.most_common(1)[0]

            existing_restriction = await self.moderation_repo.get_active_restriction(
                session, reported_id, now
            )
            if existing_restriction is None:
                expires_at = now + duration

                self.moderation_repo.create_restriction(
                    session, reported_id, user_reports[0].id, expires_at, most_common_reason
                )
                message_data = RestrictionMessageDTO(
                    bot=bot,
                    user_id=reported_id,
                    expires_at=expires_at,
                    reason_code=most_common_reason,
                    message_type=RestrictionMessageType.RECEIVED
                )
                await send_restriction_message(message_data)

            for report in user_reports:
                report.status = ReportStatus.RESOLVED
                report.decision_at = now

    async def has_user_restriction(self, user_id):
        now = datetime.now()
        async with self.local_session() as session:
            has_restriction = await self.moderation_repo.get_active_restriction(
                session, user_id, now
            )
        return has_restriction


moderation_service = ModerationService()
