from taskiq import TaskiqDepends
from sqlalchemy.ext.asyncio import AsyncSession

from app.taskiq.broker import broker
from app.taskiq.bot import bot
from app.database.utils import get_session_dependency
from app.core.services.moderation import moderation_service


@broker.task(schedule=[{"interval": "10"}])
async def process_pending_reports(
    session: AsyncSession = TaskiqDepends(get_session_dependency)
):
    await moderation_service.process_pending_reports(
        session, bot
    )
