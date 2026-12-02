from datetime import datetime, timedelta, timezone
from collections import Counter

from taskiq import TaskiqDepends
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.taskiq.broker import broker
from app.taskiq.bot import bot
from app.database.utils import get_session_dependency
from app.database.models import Report, UserRestriction
from app.core.enums.report import ReportStatus, RestrictionType, RestrictionReason
from .constant import REPORT_WINDOW
from .utils import get_restriction_duration, send_restriction_message


@broker.task(schedule=[{"interval": "10"}])
async def process_pending_reports(
    session: AsyncSession = TaskiqDepends(get_session_dependency)
):
    now = datetime.now()
    cutoff = now - REPORT_WINDOW
    reports_by_user: dict[int, list[Report]] = {}

    statement = select(Report).where(
        Report.status == ReportStatus.PENDING,
        Report.decision_at.is_(None),
        Report.created_at >= cutoff,
    )

    result = await session.exec(statement)
    reports = result.all()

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
            report.reason for report in user_reports
        )
        most_common_reason, count = reason_counts.most_common(1)[0]

        restriction_statement = select(
            UserRestriction
        ).where(
            UserRestriction.user_id == reported_id,
            UserRestriction.restriction_type == RestrictionType.SEARCH,
            UserRestriction.revoked_at.is_(None),
            (
                UserRestriction.expires_at.is_(None)
                | (UserRestriction.expires_at > now)
            ),
        )

        restriction_result = await session.exec(
            restriction_statement
        )

        existing_restriction = restriction_result.first()

        if existing_restriction is None:
            expires_at = now + duration
            session.add(
                UserRestriction(
                    user_id=reported_id,
                    restriction_type=RestrictionType.SEARCH,
                    reason_code=RestrictionReason.AUTO_MANY_REPORTS,
                    source_report_id=user_reports[0].id,
                    expires_at=expires_at
                )
            )
            await send_restriction_message(bot, reported_id, expires_at, most_common_reason)

        for report in user_reports:
            report.status = ReportStatus.RESOLVED
            report.decision_at = now
