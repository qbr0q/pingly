from taskiq import TaskiqDepends
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.taskiq.broker import broker
from app.taskiq.bot import bot
from app.database.utils import get_session_dependency
from app.database.models import Report
from app.core.enums.report import ReportStatus


@broker.task(schedule=[{"interval": "10"}])
async def test(
    session: AsyncSession = TaskiqDepends(get_session_dependency)
):
    statement = select(Report).where(
        Report.status == ReportStatus.PENDING
    )
    result = await session.exec(statement)
    print(
        len(result.all())
    )
